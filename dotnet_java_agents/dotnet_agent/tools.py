import os
import shutil
import zipfile
import git
from .gemini_client import GeminiClient

# ===============================
# Gemini Client
# ===============================
gemini = GeminiClient()

# ===============================
# Paths
# ===============================
TEMP_DIR = "./temp_repo"
OUTPUT_DIR = "./converted_projectss"
ZIP_PATH = "./converted_projectss.zip"

# ===============================
# Language Configuration
# ===============================
LANGUAGE_CONFIG = {
    "dotnet": {
        "extensions": [".cs"],
        "label": ".NET (C#)",
        "default_target_ext": ".cs"
    },
    "java": {
        "extensions": [".java"],
        "label": "Java",
        "default_target_ext": ".java"
    },
    "python": {
        "extensions": [".py"],
        "label": "Python",
        "default_target_ext": ".py"
    },
    "javascript": {
        "extensions": [".js"],
        "label": "JavaScript",
        "default_target_ext": ".js"
    },
    "typescript": {
        "extensions": [".ts"],
        "label": "TypeScript",
        "default_target_ext": ".ts"
    }
}

# ===============================
# Detect Language by Extension
# ===============================
def detect_language(filename: str):
    filename = filename.lower()
    for lang, config in LANGUAGE_CONFIG.items():
        if any(filename.endswith(ext) for ext in config["extensions"]):
            return lang
    return None

# ===============================
# Main Tool Function
# ===============================
def code_to_code(input: dict) -> dict:
    """
    Convert a GitHub repository using a source → target language map.
    Preserves full folder structure and returns a ZIP file.
    """

    repo_url = input.get("repo_url")
    language_map = input.get("language_map")

    if not repo_url or not language_map:
        raise ValueError("repo_url and language_map are required")

    # Validate language map
    for src, tgt in language_map.items():
        if src not in LANGUAGE_CONFIG or tgt not in LANGUAGE_CONFIG:
            raise ValueError(f"Unsupported language mapping: {src} → {tgt}")

    # ===============================
    # Cleanup previous runs
    # ===============================
    for path in [TEMP_DIR, OUTPUT_DIR, ZIP_PATH]:
        if os.path.exists(path):
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)

    # ===============================
    # Clone GitHub Repo
    # ===============================
    try:
        git.Repo.clone_from(repo_url, TEMP_DIR)
    except Exception as e:
        raise ValueError(f"Git clone failed: {e}")

    converted_count = 0
    copied_count = 0

    # ===============================
    # Walk Through All Files
    # ===============================
    for root, _, files in os.walk(TEMP_DIR):
        for file in files:
            source_path = os.path.join(root, file)
            relative_path = os.path.relpath(source_path, TEMP_DIR)
            target_path = os.path.join(OUTPUT_DIR, relative_path)

            source_lang = detect_language(file)

            # ===============================
            # CASE 1: Convert (language mapped)
            # ===============================
            if source_lang and source_lang in language_map:
                target_lang = language_map[source_lang]

                try:
                    with open(source_path, "r", encoding="utf-8", errors="ignore") as f:
                        source_code = f.read()

                    prompt = f"""
                    Convert the following {LANGUAGE_CONFIG[source_lang]["label"]} code
                    into {LANGUAGE_CONFIG[target_lang]["label"]} code.

                    Rules:
                    - Preserve business logic
                    - Preserve APIs if present
                    - Follow best practices of target language
                    - Do NOT explain
                    - Return ONLY converted code

                    Code:
                    {source_code}
                    """

                    target_code = gemini.generate(prompt)

                    if len(target_code.strip()) < 50:
                        continue

                    # ✅ ALWAYS apply TARGET extension
                    base, _ = os.path.splitext(relative_path)
                    relative_path = base + LANGUAGE_CONFIG[target_lang]["default_target_ext"]
                    target_path = os.path.join(OUTPUT_DIR, relative_path)

                    os.makedirs(os.path.dirname(target_path), exist_ok=True)

                    with open(target_path, "w", encoding="utf-8") as f:
                        f.write(target_code)

                    converted_count += 1

                except Exception as e:
                    print(f"❌ Failed to convert {relative_path}: {e}")

            # ===============================
            # CASE 2: Copy As-Is
            # ===============================
            else:
                try:
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                    shutil.copy2(source_path, target_path)
                    copied_count += 1
                except Exception:
                    pass

    if converted_count == 0:
        raise ValueError("No files were converted")

    # ===============================
    # Create ZIP Archive
    # ===============================
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(OUTPUT_DIR):
            for file in files:
                full_path = os.path.join(root, file)
                arcname = os.path.relpath(full_path, OUTPUT_DIR)
                zipf.write(full_path, arcname)

    return {
        "status": "SUCCESS",
        "language_map": language_map,
        "converted_files": converted_count,
        "copied_files": copied_count,
        "zip_file": ZIP_PATH
    }
