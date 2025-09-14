# LLM_Translate

LLM_Translate is a Python project for translating text using Large Language Models (LLMs). The project is designed to process and translate various file types (text, Markdown, HTML) via LLM APIs.

## Features

- Translate text between multiple languages
- Support for various file formats: .txt, .md, .html
- Configuration via environment variables (.env)
- Simple CLI interface for running translations

## Installation

1. Clone the repository (or copy files to a local directory):
   ```
   git clone <your-repository>/LLM_Translate.git
   cd LLM_Translate
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Create a `.env` file based on `.env.example` and add your API keys:
   ```
   cp .env.example .env
   # Edit .env to add 
   # LLM_MODEL = <your_model_name_here>
   # LLM_API_KEY = <your_openai_api_key_here>
   ```

## Usage

### Running via CLI

The main script is `main.py`. Run it with arguments:

```
python main.py --input test_files/sample.txt --output translated.txt --target_lang ru
```

- `--input`: Path to the input file
- `--output`: Path to the output file (optional)
- `--target_lang`: Target language for translation (e.g., 'ru' for Russian, 'en' for English)

Example:
```
python main.py --input test_files/sample.html --target_lang es --output translated_es.html
```

### Code Example

If you want to integrate translation into your own code, import and use functions from `main.py`:

```python
from main import translate_file

# Translate a file
result = translate_file(input_path="test_files/sample.txt", target_lang="fr")
print(result)
```

## Project Structure

- `main.py`: Main script for file translation
- `requirements.txt`: Project dependencies
- `.env.example`: Configuration file example
- `test_files/`: Directory with sample files for testing

## Testing

Place test files in `test_files/` and run:

```
python main.py --input test_files/sample.md --target_lang de
```

## Contributing

Contributions are welcome! Create an issue to discuss major changes.

## License

This project is licensed under the MIT License.