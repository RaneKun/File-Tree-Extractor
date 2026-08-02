# 📁 File Tree Extractor

![Python](https://img.shields.io/badge/python-3.6%2B-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A Python utility that generates a visual directory tree structure of any folder, showing nested files and subfolders with proper indentation and connectors. Perfect for documenting project structures, creating visual inventories, or analyzing directory hierarchies.

Also check out - 📁[File Name Extractor](https://github.com/RaneKun/file-name-extractor)

## ✨ Features

- **Visual Tree Output** — Generates a beautifully formatted directory tree with connectors (`├──`, `└──`, `│`)
- **Smart Sorting** — Directories are listed first, then files (alphabetically, case-insensitive)
- **Ellipsis for Large Directories** — Limits display to **10 items** per folder with `...` to indicate more contents
- **Interactive Directory Selection** — Choose any folder via user input or scan the script's directory
- **Auto‑Numbered Output** — Saves to `tree_1.txt`, `tree_2.txt`, etc. in the system temp folder — never overwrites
- **Auto‑Open** — Automatically opens the generated file after saving
- **Full Unicode Support** — Handles filenames in any language
- **Debug Mode** — Optional detailed logging for troubleshooting
- **Error Handling** — Graceful handling of permissions and encoding issues

## 📋 Requirements

- Python 3.6 or higher
- No external dependencies required (uses only standard library)

## ✏️ How it works

- This script is simply meant to be used by doubling clicking on it and then pasting the directory after which the script shall auto open the tree list for you.

## 🎯 How It Works

### 1. Choose a Directory
The script prompts you to enter a directory path. You can enter:
- Full path — `C:\Users\YourName\Documents`
- Relative path — `..\..\OtherFolder`
- `.` — the current directory
- Just press **Enter** — uses the script's own directory

### 2. Tree Generation
The script recursively scans the folder and builds a tree with:
- Directories shown with a trailing `/`
- Files shown without
- Connectors showing parent-child relationships
- Truncation at **10 items** per folder with `...`

### 3. Automatic Saving
The tree is automatically saved as a numbered file in your system's temporary folder:
- Windows: `C:\Users\YourName\AppData\Local\Temp\tree_1.txt`
- macOS: `/var/folders/.../T/tree_1.txt`
- Linux: `/tmp/tree_1.txt`

### 4. Auto‑Open
The file automatically opens in your default text editor after saving.

## 📄 Sample Output

```
================================================================================
DIRECTORY TREE GENERATOR
================================================================================
Source Directory Scanned: C:\Users\YourName\Documents\MyProject
Generated on: 2025-01-15 14:32:18.451
Total lines in tree: 247
================================================================================

MyProject/
├── src/
│   ├── main.py
│   ├── utils/
│   │   ├── helpers.py
│   │   ├── validators.py
│   │   └── ...
│   └── ...
├── tests/
│   ├── test_main.py
│   └── test_utils.py
├── README.md
├── requirements.txt
└── setup.py
```

## ⚙️ Configuration

### Debug Mode
To enable debug output (timestamps and detailed logs), set `DEBUG = True` at the top of the script:

```python
# Enable debug mode (set to False to disable debug output)
DEBUG = True
```

### Max Items Per Folder
To change how many items are shown per directory before truncating with `...`, modify the `max_items` parameter in the `generate_tree()` call:

```python
# Line near the bottom of main()
children_lines = generate_tree(target_directory, prefix="", is_last=True, max_items=10, depth=0)
```

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| **"Permission Denied"** | Run the script with appropriate permissions for the target directory |
| **No output file created** | Check write permissions for your system's temp folder |
| **File doesn't auto-open** | The script will show you the file path — you can open it manually |
| **Unicode characters display as `?`** | The script uses UTF-8 encoding; ensure your terminal supports it |
| **Directory contains thousands of files** | The `max_items` limit (10) prevents excessively large output — adjust if needed |

## 🆚 File Tree Extractor vs. File Name Extractor

| Feature | Tree Extractor | Name Extractor |
|---------|---------------|----------------|
| **Output** | Visual directory tree | Flat list of filenames |
| **Structure** | Shows nesting & hierarchy | All files in one list |
| **Directory info** | Shows directories + files | Files only |
| **Best for** | Project documentation, visual overview | File inventories, backup lists |

## 📝 Notes

- The script uses the system's **temporary folder** to save output files (never overwrites — numbered sequentially)
- Files are sorted **directories first, then files** for cleaner reading
- The `...` ellipsis appears when a folder contains more than **10 items**
- Unicode filenames are fully supported (Japanese, Arabic, Chinese, etc.)
