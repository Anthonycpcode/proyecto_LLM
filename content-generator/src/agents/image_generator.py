# src/agents/image_generator.py
"""
Image Generator Agent - Optimizado para M3 con 16GB RAM
Genera imágenes usando Stable Diffusion optimizado para MPS
"""
import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass

import torch
from diffusers import StableDiffusionPipeline, DPMSolverMultistepScheduler
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate


@dataclass
class GeneratedImage:
    """Información de imagen generada"""

    path: str
    prompt_used: str
    negative_prompt: str
    dimensions: tuple[int, int]
    seed: int


class ImageGenerator:
    """
    Agente generador de imágenes optimizado para M3 16GB.
    Usa SD 1.5 (más ligero) con optimizaciones MPS.
    """

    def __init__(
        self,
        model_id: str = "runwayml/stable-diffusion-v1-5",
        output_dir: str = "./data/generated_images",
        device: str = "mps",
        llm_model: str = "llama3.2:3b",
    ):
        self.model_id = model_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.device = device
        self.pipe = None  # Lazy loading

        # LLM para generar prompts optimizados
        self.llm = ChatOllama(
            model=llm_model,
            temperature=0.7,
            num_ctx=1024,
        )

    def _load_pipeline(self):
        """Carga el pipeline de SD de forma lazy"""
        if self.pipe is not None:
            return

        print(f"Cargando Stable Diffusion ({self.model_id})...")

        self.pipe = StableDiffusionPipeline.from_pretrained(
            self.model_id,
            torch_dtype=torch.float16,  # Menor uso de memoria
            safety_checker=None,  # Desactivar para velocidad
            requires_safety_checker=False,
        )

        # Optimizaciones para M3
        self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
            self.pipe.scheduler.config
        )

        self.pipe = self.pipe.to(self.device)

        # Habilitar attention slicing para menor uso de memoria
        self.pipe.enable_attention_slicing()

        print("Pipeline cargado correctamente")

    async def generate_prompt(
        self,
        content: str,
        style: str = "professional",
    ) -> tuple[str, str]:
        """
        Genera un prompt de imagen basado en el contenido.

        Returns:
            tuple: (prompt, negative_prompt)
        """
        prompt_template = PromptTemplate.from_template(
            """Genera un prompt para Stable Diffusion basado en este contenido:

CONTENIDO: {content}
ESTILO DESEADO: {style}

Genera:
1. PROMPT: descripción detallada de la imagen en inglés (máx 75 palabras)
2. NEGATIVE: qué evitar en la imagen

Formato:
PROMPT: [tu prompt aquí]
NEGATIVE: [negative prompt aquí]"""
        )

        chain = prompt_template | self.llm

        try:
            response = await chain.ainvoke(
                {
                    "content": content[:500],
                    "style": style,
                }
            )

            result = response.content if hasattr(response, "content") else str(response)

            # Parsear respuesta
            prompt = "professional business illustration, high quality, 4k"
            negative = "blurry, low quality, text, watermark, logo"

            if "PROMPT:" in result:
                prompt_match = result.split("PROMPT:")[-1].split("NEGATIVE:")[0]
                prompt = prompt_match.strip()[:300]

            if "NEGATIVE:" in result:
                negative = result.split("NEGATIVE:")[-1].strip()[:200]

            return prompt, negative

        except Exception as e:
            print(f"Error generando prompt: {e}")
            return (
                f"professional illustration about {style}, high quality, detailed",
                "blurry, low quality, text, watermark",
            )

    async def generate_image(
        self,
        prompt: Optional[str] = None,
        content: Optional[str] = None,
        style: str = "professional",
        width: int = 512,
        height: int = 512,
        num_inference_steps: int = 25,  # Reducido para velocidad
        guidance_scale: float = 7.5,
        seed: Optional[int] = None,
    ) -> GeneratedImage:
        """
        Genera una imagen.

        Args:
            prompt: Prompt directo (opcional)
            content: Contenido del post para generar prompt automático
            style: Estilo de imagen
            width/height: Dimensiones (512x512 recomendado para M3)
            num_inference_steps: Pasos de inferencia
            guidance_scale: Escala de guía
            seed: Semilla para reproducibilidad

        Returns:
            GeneratedImage con path e información
        """
        # Cargar pipeline si no está cargado
        self._load_pipeline()

        # Generar prompt si no se proporciona
        if prompt is None and content:
            prompt, negative_prompt = await self.generate_prompt(content, style)
        elif prompt is None:
            prompt = "professional business illustration, high quality"
            negative_prompt = "blurry, low quality, text"
        else:
            negative_prompt = "blurry, low quality, text, watermark, logo"

        # Configurar semilla
        if seed is None:
            seed = torch.randint(0, 2**32 - 1, (1,)).item()

        generator = torch.Generator(device=self.device).manual_seed(seed)

        # Generar imagen
        with torch.inference_mode():
            image = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                width=width,
                height=height,
                num_inference_steps=num_inference_steps,
                guidance_scale=guidance_scale,
                generator=generator,
            ).images[0]

        # Guardar imagen
        filename = f"generated_{seed}.png"
        filepath = self.output_dir / filename
        image.save(filepath)

        return GeneratedImage(
            path=str(filepath),
            prompt_used=prompt,
            negative_prompt=negative_prompt,
            dimensions=(width, height),
            seed=seed,
        )

    def unload_model(self):
        """Descarga el modelo de memoria"""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if torch.backends.mps.is_available():
                torch.mps.empty_cache()
            print("Modelo descargado de memoria")

    def get_memory_usage(self) -> dict:
        """Obtiene uso de memoria del modelo"""
        if torch.backends.mps.is_available():
            allocated = torch.mps.driver_allocated_memory() / (1024**3)
            return {
                "allocated_gb": round(allocated, 2),
                "device": "mps",
                "model_loaded": self.pipe is not None,
            }
        return {"device": "cpu", "model_loaded": self.pipe is not None}
