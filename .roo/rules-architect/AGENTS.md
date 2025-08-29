# Project Architecture Rules (Non-Obvious Only)

- Uses Litestar web framework for API endpoints
- jmcomic library for downloading content
- img2pdf for converting images to PDF
- YAML configuration file (option.yml) for settings
- Static file serving for PDF downloads
- Custom R response class for API responses
- Global exception handler for all exceptions
- PDF files are generated in a configurable directory