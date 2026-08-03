import os
import sys
import traceback
from datetime import datetime
import tempfile
import subprocess
import platform

# Enable debug mode (set to False to disable debug output)
DEBUG = True

def debug_print(message, level="INFO"):
    """Print debug messages with timestamp"""
    if DEBUG:
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[{timestamp}] [{level}] {message}")

def open_file(file_path):
    """Open the given file with the system's default application."""
    debug_print(f"Attempting to open file: {file_path}")
    try:
        system = platform.system()
        if system == "Windows":
            os.startfile(file_path)
        elif system == "Darwin":  # macOS
            subprocess.run(["open", file_path], check=True)
        else:  # Linux and others
            subprocess.run(["xdg-open", file_path], check=True)
        debug_print(f"File opened successfully: {file_path}")
    except Exception as e:
        debug_print(f"Error opening file: {e}", "ERROR")
        print(f"\n⚠️ Could not open the file automatically: {e}")
        print(f"   You can manually open: {file_path}")

def get_user_directory():
    """
    Ask user for directory path and validate it
    """
    debug_print("Requesting directory path from user")
    
    while True:
        print("\n" + "="*80)
        print("📂 DIRECTORY SELECTION")
        print("="*80)
        print("Enter the path of the directory you want to generate a tree for.")
        print("You can enter:")
        print("  - Full path (e.g., C:\\Users\\YourName\\Documents)")
        print("  - Relative path (e.g., ..\\..\\OtherFolder)")
        print("  - . (current directory)")
        print("  - Just press Enter to scan the same directory as this script")
        
        user_input = input("\n📁 Directory path: ").strip()
        
        # If user presses Enter, use script directory
        if not user_input:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            user_input = script_dir
            debug_print(f"User selected default (script directory): {user_input}")
            print(f"\n✓ Using script directory: {user_input}")
        
        # Expand user home directory if ~ is used
        if user_input.startswith('~'):
            user_input = os.path.expanduser(user_input)
            debug_print(f"Expanded home directory to: {user_input}")
        
        # Convert to absolute path
        try:
            absolute_path = os.path.abspath(user_input)
            debug_print(f"Absolute path: {absolute_path}")
        except Exception as e:
            debug_print(f"Error converting to absolute path: {e}", "ERROR")
            print(f"\n❌ Invalid path format: {user_input}")
            continue
        
        # Check if directory exists
        if not os.path.exists(absolute_path):
            debug_print(f"Directory does not exist: {absolute_path}", "ERROR")
            print(f"\n❌ Directory does not exist: {absolute_path}")
            retry = input("Would you like to try again? (y/n): ").strip().lower()
            if retry != 'y':
                debug_print("User chose to exit due to invalid directory")
                return None
            continue
        
        # Check if it's a directory
        if not os.path.isdir(absolute_path):
            debug_print(f"Path is not a directory: {absolute_path}", "ERROR")
            print(f"\n❌ Path is not a directory: {absolute_path}")
            retry = input("Would you like to try again? (y/n): ").strip().lower()
            if retry != 'y':
                debug_print("User chose to exit due to non-directory path")
                return None
            continue
        
        # Check read permissions
        if not os.access(absolute_path, os.R_OK):
            debug_print(f"No read permission for directory: {absolute_path}", "ERROR")
            print(f"\n❌ No read permission for directory: {absolute_path}")
            retry = input("Would you like to try again? (y/n): ").strip().lower()
            if retry != 'y':
                debug_print("User chose to exit due to permission denied")
                return None
            continue
        
        # Valid directory found
        debug_print(f"Valid directory selected: {absolute_path}")
        return absolute_path

def generate_tree(directory_path, prefix="", is_last=True, max_items=10, depth=0):
    """
    Recursively generate a tree structure as a list of strings.
    Each directory shows at most 'max_items' entries; if there are more,
    an ellipsis line is added.
    """
    debug_print(f"Generating tree for: {directory_path} at depth {depth} (max_items={max_items})")
    lines = []
    
    try:
        # Get all items in the directory
        items = os.listdir(directory_path)
        debug_print(f"Found {len(items)} items in {directory_path}")
    except PermissionError:
        debug_print(f"Permission denied reading {directory_path}", "WARNING")
        lines.append(f"{prefix}└── [Permission Denied]")
        return lines
    except Exception as e:
        debug_print(f"Error listing {directory_path}: {e}", "ERROR")
        lines.append(f"{prefix}└── [Error: {e}]")
        return lines

    # Separate directories and files
    dirs = []
    files = []
    for item in items:
        full_path = os.path.join(directory_path, item)
        try:
            if os.path.isdir(full_path):
                dirs.append(item)
            else:
                files.append(item)
        except Exception:
            # If we can't determine, treat as file
            files.append(item)
    
    # Sort alphabetically (case-insensitive for user-friendly order)
    dirs.sort(key=str.lower)
    files.sort(key=str.lower)
    
    # Combine: directories first, then files
    sorted_items = dirs + files
    
    # Limit the number of displayed items
    total_items = len(sorted_items)
    display_items = sorted_items[:max_items]
    truncated = total_items > max_items
    
    # Determine the connector for each item
    for idx, item in enumerate(display_items):
        is_last_item = (idx == len(display_items) - 1) and not truncated
        # If there are more items after this one and we are not at the last displayed item,
        # use '├── '; if this is the last displayed item (and there may be ...), use '└── '
        connector = "└── " if is_last_item else "├── "
        
        # Build the line for this item
        full_path = os.path.join(directory_path, item)
        is_dir = os.path.isdir(full_path)
        # Append '/' to directory names for clarity
        display_name = item + ("/" if is_dir else "")
        line = f"{prefix}{connector}{display_name}"
        lines.append(line)
        
        # If it's a directory, recurse
        if is_dir:
            # Determine the prefix for the next level
            # If this is the last item in the current list (and no truncation after),
            # use spaces, otherwise use '│   '
            if is_last_item and not truncated:
                new_prefix = prefix + "    "
            else:
                new_prefix = prefix + "│   "
            # Recursively build the subtree (pass same max_items)
            subtree = generate_tree(full_path, new_prefix, is_last_item, max_items, depth+1)
            lines.extend(subtree)
    
    # If truncated, add the ellipsis line
    if truncated:
        lines.append(f"{prefix}└── ...")
    
    return lines

def save_tree_to_text(tree_lines, source_directory, output_filename="tree_list.txt"):
    """
    Save the tree lines to a text file in the system's temporary folder
    with a numbered naming scheme so that results are never overwritten.
    """
    debug_print(f"Saving tree ({len(tree_lines)} lines) to temporary folder with numbering")
    
    temp_dir = tempfile.gettempdir()
    debug_print(f"Temporary directory: {temp_dir}")
    
    # Find existing tree_*.txt files to determine the next number
    import glob
    pattern = "tree_*.txt"
    existing_files = glob.glob(os.path.join(temp_dir, pattern))
    max_num = 0
    for f in existing_files:
        base = os.path.basename(f)
        try:
            num_str = base[len("tree_"):-len(".txt")]
            if num_str.isdigit():
                num = int(num_str)
                if num > max_num:
                    max_num = num
        except:
            continue
    next_num = max_num + 1
    output_filename = f"tree_{next_num}.txt"
    output_path = os.path.join(temp_dir, output_filename)
    
    debug_print(f"Generated numbered filename: {output_filename}")
    debug_print(f"Output path: {output_path}")
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("="*80 + "\n")
            f.write("DIRECTORY TREE GENERATOR\n")
            f.write("="*80 + "\n")
            f.write(f"Source Directory Scanned: {source_directory}\n")
            f.write(f"Generated on: {datetime.now()}\n")
            f.write(f"Total lines in tree: {len(tree_lines)}\n")
            f.write("="*80 + "\n\n")
            
            # Write the tree lines
            for line in tree_lines:
                try:
                    f.write(line + "\n")
                except UnicodeEncodeError:
                    # Fallback: replace problematic characters
                    f.write(line.encode('utf-8', 'ignore').decode('utf-8') + "\n")
        
        debug_print(f"✓ Tree saved successfully to: {output_path}")
        return output_path
    except Exception as e:
        debug_print(f"Error saving tree: {e}", "ERROR")
        debug_print(traceback.format_exc(), "ERROR")
        return None

def main():
    """Main function to run the script"""
    debug_print("="*60)
    debug_print("DIRECTORY TREE GENERATOR STARTED")
    debug_print("="*60)
    
    # Get directory from user
    target_directory = get_user_directory()
    if not target_directory:
        debug_print("No valid directory selected, exiting", "ERROR")
        print("\n❌ No valid directory selected. Exiting...")
        return
    
    debug_print(f"Target directory confirmed: {target_directory}")
    
    # Generate tree structure
    print("\n" + "="*80)
    print("🌳 Generating directory tree...")
    print("="*80)
    
    # Root line: just the directory name with a trailing slash
    root_name = os.path.basename(target_directory) + "/"
    tree_lines = [root_name]
    
    # --- Handle root directory manually (no limit) ---
    try:
        all_root_items = os.listdir(target_directory)
        debug_print(f"Root has {len(all_root_items)} items (will show all)")
    except Exception as e:
        debug_print(f"Error listing root: {e}", "ERROR")
        tree_lines.append(f"└── [Error: {e}]")
        # Still try to save what we have
    else:
        # Separate dirs and files
        dirs = []
        files = []
        for item in all_root_items:
            full_path = os.path.join(target_directory, item)
            try:
                if os.path.isdir(full_path):
                    dirs.append(item)
                else:
                    files.append(item)
            except Exception:
                files.append(item)
        dirs.sort(key=str.lower)
        files.sort(key=str.lower)
        combined = dirs + files
        
        # Iterate over all root items
        for idx, item in enumerate(combined):
            is_last_item = (idx == len(combined) - 1)
            connector = "└── " if is_last_item else "├── "
            full_path = os.path.join(target_directory, item)
            is_dir = os.path.isdir(full_path)
            display_name = item + ("/" if is_dir else "")
            line = connector + display_name
            tree_lines.append(line)
            
            if is_dir:
                # For subdirectories, recursively generate tree with limit 10
                new_prefix = "    " if is_last_item else "│   "
                subtree = generate_tree(full_path, prefix=new_prefix, is_last=is_last_item, max_items=10, depth=1)
                tree_lines.extend(subtree)
    
    # Display preview
    print("\n📋 Tree preview (first 20 lines):")
    preview_lines = tree_lines[:20]
    for line in preview_lines:
        print(f"   {line}")
    if len(tree_lines) > 20:
        print(f"   ... and {len(tree_lines)-20} more lines")
    
    print(f"\n{'='*80}")
    
    # Auto-save to file
    debug_print("Auto-saving to temporary folder with numbering...")
    saved_path = save_tree_to_text(tree_lines, target_directory)
    
    if saved_path:
        print(f"\n✅ Tree automatically saved to: {saved_path}")
        print(f"   (Saved in the system temporary folder)")
        debug_print("Auto-save completed successfully")
        open_file(saved_path)
    else:
        print(f"\n❌ Failed to save tree automatically")
        debug_print("Auto-save failed", "ERROR")
    
    debug_print("="*60)
    debug_print("SCRIPT COMPLETED")
    debug_print("="*60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        debug_print("\nScript interrupted by user", "WARNING")
        print("\n\n⚠️  Script cancelled by user")
    except Exception as e:
        debug_print(f"Unexpected error in main: {e}", "ERROR")
        debug_print(traceback.format_exc(), "ERROR")
        print(f"\n❌ An unexpected error occurred: {e}")
        input("\nPress Enter to exit...")
