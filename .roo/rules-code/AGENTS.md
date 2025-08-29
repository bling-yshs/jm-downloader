# Project Coding Rules (Non-Obvious Only)

- Always use the R class from schemas.py for API responses (ensures consistent formatting)
- API endpoints must be implemented as functions with appropriate decorators from Litestar
- All exceptions should be handled by the global exception handler in exception_handlers.py
- Configuration must be loaded from option.yml using the load_option() function
- PDF generation is handled through the img2pdf plugin configured in option.yml
- When adding new dependencies, use `uv add package_name`
- Follow PEP 8 style guide with type hints for all function parameters and return values