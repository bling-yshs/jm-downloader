# Project Documentation Rules (Non-Obvious Only)

- The project uses YAML configuration file (option.yml) for settings
- API responses must use the R class (schemas.py) for consistent formatting
- PDF generation is done through img2pdf plugin configured in option.yml
- The application serves static files from the PDF directory
- Configuration loading and PDF path building are handled by custom functions