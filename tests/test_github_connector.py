"""
Test GitHub Connector
Quick test to verify GitHub connection and repository cloning works.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from github_connector import GitHubConnector


def test_github_connection():
    """Test basic GitHub connection functionality."""
    
    print("=== GitHub Connector Test ===\n")
    
    # Check for GitHub token
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("❌ ERROR: GITHUB_TOKEN environment variable not set")
        print("\nTo set it:")
        print("  export GITHUB_TOKEN='your_github_token'")
        return False
    
    print(f"✓ GitHub token found (length: {len(token)})\n")
    
    # Initialize connector
    try:
        connector = GitHubConnector(token)
        print("✓ GitHubConnector initialized\n")
    except Exception as e:
        print(f"❌ Failed to initialize connector: {e}")
        return False
    
    # Test with a small public repository
    test_repo = "https://github.com/octocat/Hello-World"
    test_branch = "master"
    
    print(f"Testing with repository: {test_repo}")
    print(f"Branch: {test_branch}\n")
    
    # Connect to repository
    result = connector.connect_repo(test_repo, test_branch)
    
    if result['status'] == 'error':
        print(f"❌ Failed to connect: {result['message']}")
        return False
    
    print(f"✓ {result['message']}")
    print(f"  Path: {result['repo_path']}\n")
    
    # Get file tree
    try:
        file_tree = connector.get_file_tree()
        print("✓ File tree retrieved:")
        for lang, files in file_tree.items():
            print(f"  {lang}: {len(files)} file(s)")
            for file in files[:3]:  # Show first 3 files
                print(f"    - {file}")
            if len(files) > 3:
                print(f"    ... and {len(files) - 3} more")
        print()
    except Exception as e:
        print(f"❌ Failed to get file tree: {e}")
        connector.cleanup()
        return False
    
    # Get repository stats
    try:
        stats = connector.get_repo_stats()
        print("✓ Repository statistics:")
        print(f"  Total files: {stats['total_files']}")
        print(f"  Total LOC: {stats['total_loc']}")
        print(f"  Languages: {', '.join(stats['languages'])}")
        print()
    except Exception as e:
        print(f"❌ Failed to get repo stats: {e}")
        connector.cleanup()
        return False
    
    # Test reading a file
    try:
        if file_tree:
            # Get first file from first language
            first_lang = list(file_tree.keys())[0]
            first_file = file_tree[first_lang][0]
            
            content = connector.get_file_content(first_file)
            print(f"✓ Successfully read file: {first_file}")
            print(f"  Size: {len(content)} characters")
            print(f"  Preview: {content[:100]}...\n")
    except Exception as e:
        print(f"❌ Failed to read file: {e}")
        connector.cleanup()
        return False
    
    # Cleanup
    try:
        connector.cleanup()
        print("✓ Cleanup completed\n")
    except Exception as e:
        print(f"⚠ Cleanup warning: {e}\n")
    
    print("=== All Tests Passed ✓ ===")
    return True


if __name__ == "__main__":
    success = test_github_connection()
    sys.exit(0 if success else 1)
