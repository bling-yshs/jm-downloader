# Project Debug Rules (Non-Obvious Only)

- All exceptions are handled by the global exception handler in exception_handlers.py
- Configuration is loaded from option.yml file
- PDF files are generated in the result/pdf/ directory by default
- Static files are served from the PDF directory
- Logs are not explicitly configured in the application