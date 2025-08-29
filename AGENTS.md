# AGENTS.md

This file provides guidance to agents when working with code in this repository.

## Build/Run Commands
- Run server: `uv run uvicorn main:app --host 0.0.0.0 --port 8000`
- Install dependencies: `uv sync`
- Add dependency: `uv add package_name`

## Core Architecture
- Uses Litestar web framework
- jmcomic library for downloading content
- img2pdf for converting images to PDF
- YAML configuration file (option.yml) for settings
- Static file serving for PDF downloads
- Custom R response class for API responses
- Global exception handler in exception_handlers.py

## Critical Patterns
- API responses must use the R class (schemas.py) for consistent formatting
- All exceptions are handled by the global exception handler
- PDF generation is done through img2pdf plugin configured in option.yml
- Configuration is loaded from option.yml file
- PDF files are served from a static directory

## Code Style
- Use type hints for all function parameters and return values
- Follow PEP 8 style guide
- Use snake_case for variable and function names
- Use docstrings for functions and classes
- Keep functions small and focused
- Use meaningful variable names

## Testing
- No formal testing setup exists in the project