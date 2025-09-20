import argparse
import os
from dotenv import load_dotenv
from pathlib import Path
from litellm import completion

def get_files(input_path: Path) -> list[Path]:
    """Get list of supported files from input path (file or directory)."""
    if not input_path.exists():
        raise ValueError(f"Path does not exist: {input_path}")
    
    supported_exts = {'.txt', '.md', '.html'}
    if input_path.is_file():
        if input_path.suffix.lower() in supported_exts:
            return [input_path]
        else:
            raise ValueError(f"Unsupported file extension: {input_path.suffix}")
    elif input_path.is_dir():
        files = []
        for ext in supported_exts:
            files.extend(input_path.rglob(f"*{ext}"))
        return list(files)
    else:
        raise ValueError(f"Invalid path: {input_path}")

def translate_text(content: str, file_ext: str, source_lang: str, target_lang: str, model: str, api_key: str) -> str:
    """Translate file content using LiteLLM, preserving structure with chunking."""
    CHUNK_SIZE = 2000  # Characters per chunk
    
    if len(content) <= CHUNK_SIZE:
        return _translate_chunk(content, file_ext, source_lang, target_lang, model, api_key)
    
    # Chunk the content
    chunks = []
    start = 0
    while start < len(content):
        end = start + CHUNK_SIZE
        # Try to chunk at sentence boundary
        if end < len(content):
            end = content.rfind('.', start, end) + 1
            if end <= start:
                end = start + CHUNK_SIZE
        chunks.append(content[start:end])
        start = end
    
    translated_chunks = []
    for i, chunk in enumerate(chunks):
        print(f"Translating chunk {i+1}/{len(chunks)}")
        try:
            translated_chunk = _translate_chunk(chunk, file_ext, source_lang, target_lang, model, api_key)
            translated_chunks.append(translated_chunk)
        except Exception as e:
            print(f"Error translating chunk {i+1}: {e}")
            translated_chunks.append(chunk)  # Keep original if translation fails
    
    return ''.join(translated_chunks)

def _translate_chunk(chunk: str, file_ext: str, source_lang: str, target_lang: str, model: str, api_key: str) -> str:
    """Translate a single chunk."""
    file_type = file_ext.lstrip('.')
    prompt = f"""Translate the following {file_type} content chunk from {source_lang} to {target_lang}.
This is part of a larger file. Preserve the exact structure, formatting, tags (for HTML), and markdown syntax (for MD).
Only translate the textual content in this chunk, do not add, remove, or alter any non-text elements, tags, or syntax.
Do not include any explanations or additional text.

Content chunk:
{chunk}"""

    messages = [
        {"role": "system", "content": "You are a precise translator. Follow instructions exactly, maintaining all structure."},
        {"role": "user", "content": prompt}
    ]
    
    response = completion(
        model=model,
        api_key=api_key,
        messages=messages,
        temperature=0.1,
        max_tokens=2048,
        stream=False
    )
    
    return response.choices[0].message.content.strip()

def save_single_file(orig_path: Path, trans_content: str, input_path_obj: Path, output_path_obj: Path) -> bool:
    """Save single translated file immediately."""
    try:
        if input_path_obj.is_file():
            rel_path = orig_path.name
        else:
            rel_path = orig_path.relative_to(input_path_obj)
        save_path = output_path_obj / rel_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_text(trans_content, encoding='utf-8')
        print(f"Saved immediately: {save_path}")
        return True
    except Exception as e:
        print(f"Error saving {orig_path}: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Translate files using LLM via LiteLLM")
    parser.add_argument("input_path", type=str, help="Path to input file or directory")
    parser.add_argument("--output_path", type=str, default="translated", help="Output directory (default: translated)")
    parser.add_argument("--source_lang", type=str, default="en", help="Source language (default: en)")
    parser.add_argument("--target_lang", type=str, default="uk", help="Target language (default: uk)")
    
    args = parser.parse_args()
    
    # Load environment variables
    load_dotenv()
    
    model = os.getenv("LLM_MODEL")
    if not model:
        raise ValueError("LLM_MODEL not set in .env file")
    
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise ValueError("LLM_API_KEY not set in .env file")
    
    print(f"Model: {model}")
    print(f"Input path: {args.input_path}")
    print(f"Output path: {args.output_path}")
    print(f"Source lang: {args.source_lang}")
    print(f"Target lang: {args.target_lang}")
    
    try:
        input_path_obj = Path(args.input_path)
        files = get_files(input_path_obj)
        print(f"Found {len(files)} files to translate.")
        
        if not files:
            print("No supported files found.")
            return
        
        output_path_obj = Path(args.output_path)
        output_path_obj.mkdir(exist_ok=True)
        saved_count = 0
        
        for file_path in files:
            try:
                print(f"Processing {file_path}")
                content = file_path.read_text(encoding='utf-8')
                file_ext = file_path.suffix
                translated_content = translate_text(content, file_ext, args.source_lang, args.target_lang, model, api_key)
                print(f"Translated content preview: {translated_content[:100]}...")
                
                # Save immediately after translation
                if save_single_file(file_path, translated_content, input_path_obj, output_path_obj):
                    saved_count += 1
                else:
                    print(f"Failed to save {file_path}")
            except Exception as e:
                print(f"Error processing {file_path}: {e}")
                continue
        
        print(f"Translation complete. {saved_count} files saved immediately.")
        
    except Exception as e:
        print(f"Error in main execution: {e}")
        raise

if __name__ == "__main__":
    main()