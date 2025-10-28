#!/usr/bin/env python3
"""AION OS AI Shell entrypoint."""

from __future__ import annotations

import os
import shlex
import subprocess
from pathlib import Path
from typing import Optional

ONLINE_CHECK_HOST = "8.8.8.8"


def check_online() -> bool:
    """Return True if the system appears to have Internet access."""
    try:
        subprocess.run(
            ["ping", "-c", "1", "-W", "1", ONLINE_CHECK_HOST],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        return True
    except Exception:
        return False


class OpenAIClient:
    """Lazy wrapper around the OpenAI client API."""

    def __init__(self, api_key: str) -> None:
        self.api_key = api_key
        self._client = None

    def _ensure_client(self):
        if self._client is not None:
            return
        try:
            from openai import OpenAI  # type: ignore
        except Exception as exc:  # pragma: no cover - defensive
            raise RuntimeError(
                "OpenAI SDK is not available. Install the 'openai' package."
            ) from exc
        self._client = OpenAI(api_key=self.api_key)

    def complete(self, prompt: str) -> str:
        self._ensure_client()
        assert self._client is not None
        response = self._client.responses.create(
            model="gpt-4.1-mini",
            input=[
                {
                    "role": "system",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "You are the interactive assistant inside the AION OS AI shell. "
                                "Provide concise, helpful answers."
                            ),
                        }
                    ],
                },
                {
                    "role": "user",
                    "content": [{"type": "text", "text": prompt}],
                },
            ],
        )
        if not response.output:
            return "Lo siento, no recibí ninguna respuesta del modelo."
        parts = []
        for item in response.output:
            if hasattr(item, "content") and item.content:
                for block in item.content:
                    if block.get("type") == "output_text":
                        parts.append(block.get("text", ""))
        return "\n".join(parts).strip() or "Lo siento, la respuesta llegó vacía."


class AIONShell:
    def __init__(self) -> None:
        self.base_path = Path.cwd()
        self.online = check_online()
        self.api_key = os.environ.get("OPENAI_API_KEY") if self.online else None
        self.openai_client: Optional[OpenAIClient] = None
        if self.online and self.api_key:
            try:
                self.openai_client = OpenAIClient(self.api_key)
            except Exception as exc:
                print(f"⚠️  No se pudo inicializar el cliente de OpenAI: {exc}")
                self.openai_client = None

    def banner(self) -> None:
        print("🧠 AION OS AI Shell v1.0")
        if self.openai_client:
            print("🌐 Modo online detectado — OpenAI listo para usar.")
        elif self.online:
            print("🌐 Conectividad detectada, pero falta la clave OPENAI_API_KEY.")
            print("   Continuando en modo local básico.")
        else:
            print("⚙️  Modo local sin conexión.")
        print("Escribe 'ayuda' para ver comandos locales o 'salir' para terminar.")

    def run(self) -> None:
        self.banner()
        while True:
            try:
                user_input = input("aion> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSaliendo de AION OS AI Shell. ¡Hasta luego!")
                return

            if not user_input:
                continue
            if user_input.lower() == "salir":
                print("Saliendo de AION OS AI Shell. ¡Hasta luego!")
                return

            if self.openai_client:
                try:
                    response = self.openai_client.complete(user_input)
                    print(response)
                    continue
                except Exception as exc:
                    print(f"⚠️  Falló la consulta al servicio OpenAI: {exc}")
                    print("   Cambiando a modo local básico.")
                    self.openai_client = None

            self.handle_local_command(user_input)

    def handle_local_command(self, command: str) -> None:
        lowered = command.lower()
        if lowered.startswith("crear archivo"):
            self._handle_create(command)
        elif lowered.startswith("leer archivo"):
            self._handle_read(command)
        elif lowered.startswith("borrar archivo"):
            self._handle_delete(command)
        elif lowered == "listar archivos":
            self._handle_list()
        elif lowered == "ayuda":
            self._print_help()
        else:
            print(
                "Comando no reconocido. Usa 'ayuda' para ver los comandos disponibles."
            )

    def _handle_create(self, command: str) -> None:
        # Expected format: crear archivo <nombre> con el texto <contenido>
        parts = command.split(" con el texto ", 1)
        if len(parts) != 2:
            print("Formato inválido. Ejemplo: crear archivo notas.txt con el texto Hola")
            return
        prefix, content = parts
        tokens = shlex.split(prefix)
        if len(tokens) < 3:
            print("Especifica el nombre del archivo.")
            return
        filename = tokens[2]
        target = (self.base_path / filename).resolve()
        if not str(target).startswith(str(self.base_path.resolve())):
            print("Por seguridad, solo se permiten archivos dentro del directorio actual.")
            return
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
            print(f"Archivo '{filename}' creado correctamente.")
        except Exception as exc:
            print(f"Error al crear el archivo: {exc}")

    def _handle_read(self, command: str) -> None:
        tokens = shlex.split(command)
        if len(tokens) < 3:
            print("Formato inválido. Ejemplo: leer archivo notas.txt")
            return
        filename = tokens[2]
        target = (self.base_path / filename).resolve()
        if not str(target).startswith(str(self.base_path.resolve())):
            print("Por seguridad, solo se permiten archivos dentro del directorio actual.")
            return
        try:
            content = target.read_text(encoding="utf-8")
            print("--- contenido inicio ---")
            print(content)
            print("--- contenido fin ---")
        except FileNotFoundError:
            print(f"El archivo '{filename}' no existe.")
        except Exception as exc:
            print(f"Error al leer el archivo: {exc}")

    def _handle_delete(self, command: str) -> None:
        tokens = shlex.split(command)
        if len(tokens) < 3:
            print("Formato inválido. Ejemplo: borrar archivo notas.txt")
            return
        filename = tokens[2]
        target = (self.base_path / filename).resolve()
        if not str(target).startswith(str(self.base_path.resolve())):
            print("Por seguridad, solo se permiten archivos dentro del directorio actual.")
            return
        try:
            target.unlink()
            print(f"Archivo '{filename}' eliminado.")
        except FileNotFoundError:
            print(f"El archivo '{filename}' no existe.")
        except Exception as exc:
            print(f"Error al eliminar el archivo: {exc}")

    def _handle_list(self) -> None:
        entries = sorted(self.base_path.iterdir())
        if not entries:
            print("No hay archivos en el directorio actual.")
            return
        for entry in entries:
            marker = "/" if entry.is_dir() else ""
            print(f"- {entry.name}{marker}")

    def _print_help(self) -> None:
        print("Comandos disponibles en modo local:")
        print("  crear archivo <nombre> con el texto <contenido>")
        print("  leer archivo <nombre>")
        print("  borrar archivo <nombre>")
        print("  listar archivos")
        print("  ayuda")
        print("  salir")


def main() -> None:
    shell = AIONShell()
    shell.run()


if __name__ == "__main__":
    main()
