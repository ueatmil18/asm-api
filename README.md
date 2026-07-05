# asm-api 0.1.0

API HTTP para exponer `asm-core` mediante FastAPI.

## Principios

- usa `asm_core.Image` como unica fachada del motor
- toda imagen se analiza en modo solo lectura
- no implementa escritura sobre imagenes
- la extraccion solo escribe dentro de `exports/`

## Estructura

```text
asm-api/
  src/
    asm_api/
      main.py
      schemas.py
      services.py
      config.py
  tests/
  exports/
  README.md
  requirements.txt
```

## Instalacion

```powershell
cd D:\Proyectos2026\asm-api
python -m pip install -r requirements.txt
```

## Ejecucion

```powershell
uvicorn asm_api.main:app --app-dir src --reload
```

## CORS de desarrollo

Orígenes permitidos por defecto:

- `http://127.0.0.1:5173`
- `http://localhost:5173`

Puede redefinirse con la variable de entorno `ASM_API_CORS_ORIGINS`.

## Endpoints

- `GET /health`
- `POST /inspect`
- `POST /storage-map`
- `POST /roms`
- `POST /extract`

## Ejemplos

```json
POST /inspect
{
  "image_path": "D:/imagenes/MIIAMGEN.img",
  "include_sha256": true
}
```

```json
POST /extract
{
  "image_path": "D:/imagenes/MIIAMGEN.img",
  "name": "mario.gba",
  "export_subdir": "session_001"
}
```

## Publicacion del repositorio

- guia de contribucion: `CONTRIBUTING.md`
- normas de comunidad: `CODE_OF_CONDUCT.md`
- reporte de seguridad: `SECURITY.md`
- historial de cambios: `CHANGELOG.md`

## Licencia

MIT. Ver `LICENSE`.
