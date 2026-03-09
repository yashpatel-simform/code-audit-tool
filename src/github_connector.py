"""
GitHub Connector Module
Handles authentication, repository cloning, and file retrieval from GitHub.
"""

import os
import json
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import subprocess


class GitHubConnector:
    """Connect to GitHub repositories and fetch code for auditing."""
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub connector.
        
        Args:
            token: GitHub personal access token. If None, uses GITHUB_TOKEN env var
        """
        self.token = token or os.getenv('GITHUB_TOKEN')
        if not self.token:
            raise ValueError("GitHub token required. Set GITHUB_TOKEN env var or pass token parameter.")
        
        self.repo_path: Optional[Path] = None
        self.repo_url: Optional[str] = None
        self.branch: str = "main"
    
    def connect_repo(self, repo_url: str, branch: str = "main") -> Dict[str, any]:
        """
        Connect to a GitHub repository and clone it locally.
        
        Args:
            repo_url: GitHub repository URL (https://github.com/owner/repo)
            branch: Branch name to checkout (default: main)
            
        Returns:
            Dict with connection info: {status, repo_path, branch, url}
        """
        self.repo_url = repo_url
        self.branch = branch
        
        # Extract repo name from URL
        repo_name = repo_url.rstrip('/').split('/')[-1].replace('.git', '')
        
        # Create temporary directory for cloning
        clone_dir = Path.home() / '.code-audit-tool' / 'repos' / repo_name
        clone_dir.parent.mkdir(parents=True, exist_ok=True)
        
        # Remove existing clone if present
        if clone_dir.exists():
            print(f"Removing existing clone at {clone_dir}")
            subprocess.run(['rm', '-rf', str(clone_dir)], check=True)
        
        # Clone repository with authentication
        auth_url = self._add_auth_to_url(repo_url)
        
        try:
            print(f"Cloning {repo_url} (branch: {branch})...")
            result = subprocess.run(
                ['git', 'clone', '--branch', branch, '--depth', '1', auth_url, str(clone_dir)],
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if result.returncode != 0:
                return {
                    'status': 'error',
                    'message': f"Failed to clone repository: {result.stderr}",
                    'repo_path': None
                }
            
            self.repo_path = clone_dir
            
            return {
                'status': 'success',
                'message': f"Successfully cloned {repo_name}",
                'repo_path': str(clone_dir),
                'branch': branch,
                'url': repo_url
            }
            
        except subprocess.TimeoutExpired:
            return {
                'status': 'error',
                'message': 'Clone operation timed out (>5 minutes)',
                'repo_path': None
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Unexpected error: {str(e)}",
                'repo_path': None
            }
    
    def _add_auth_to_url(self, url: str) -> str:
        """Add authentication token to GitHub URL."""
        if url.startswith('https://github.com/'):
            return url.replace('https://github.com/', f'https://{self.token}@github.com/')
        return url
    
    def get_file_tree(self, extensions: Optional[List[str]] = None) -> Dict[str, List[str]]:
        """
        Get file tree of the cloned repository, grouped by language.
        
        Args:
            extensions: List of file extensions to include (e.g., ['.py', '.js'])
                       If None, includes common code files
                       
        Returns:
            Dict mapping language to list of file paths
        """
        if not self.repo_path or not self.repo_path.exists():
            raise RuntimeError("Repository not cloned. Call connect_repo() first.")
        
        # Default extensions if not specified
        if extensions is None:
            extensions = [
                '.py', '.js', '.jsx', '.ts', '.tsx',  # Python, JavaScript, TypeScript
                '.cs', '.java', '.go', '.rb', '.php',  # C#, Java, Go, Ruby, PHP
                '.cpp', '.c', '.h', '.rs', '.swift'    # C++, C, Rust, Swift
            ]
        
        # Extension to language mapping
        ext_to_lang = {
            '.py': 'Python',
            '.js': 'JavaScript', '.jsx': 'JavaScript',
            '.ts': 'TypeScript', '.tsx': 'TypeScript',
            '.cs': 'C#',
            '.java': 'Java',
            '.go': 'Go',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.cpp': 'C++', '.c': 'C', '.h': 'C/C++',
            '.rs': 'Rust',
            '.swift': 'Swift'
        }
        
        # Directories to exclude
        exclude_dirs = {
            'node_modules', '.git', 'dist', 'build', '__pycache__',
            '.venv', 'venv', 'env', 'target', 'bin', 'obj', '.next',
            'coverage', '.pytest_cache', '.mypy_cache'
        }
        
        file_tree = {}
        
        for root, dirs, files in os.walk(self.repo_path):
            # Remove excluded directories from search
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                ext = file_path.suffix.lower()
                
                if ext in extensions:
                    lang = ext_to_lang.get(ext, f'Other{ext}')
                    rel_path = file_path.relative_to(self.repo_path)
                    
                    if lang not in file_tree:
                        file_tree[lang] = []
                    file_tree[lang].append(str(rel_path))
        
        return file_tree
    
    def get_file_content(self, relative_path: str) -> str:
        """
        Read content of a specific file from the repository.
        
        Args:
            relative_path: Path relative to repository root
            
        Returns:
            File content as string
        """
        if not self.repo_path:
            raise RuntimeError("Repository not cloned. Call connect_repo() first.")
        
        file_path = self.repo_path / relative_path
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {relative_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Handle binary files
            return f"[Binary file: {relative_path}]"
    
    def get_repo_stats(self) -> Dict[str, any]:
        """
        Get statistics about the cloned repository.
        
        Returns:
            Dict with repo statistics
        """
        if not self.repo_path:
            raise RuntimeError("Repository not cloned. Call connect_repo() first.")
        
        file_tree = self.get_file_tree()
        
        total_files = sum(len(files) for files in file_tree.values())
        
        # Count lines of code
        total_loc = 0
        for files in file_tree.values():
            for file_path in files:
                try:
                    content = self.get_file_content(file_path)
                    total_loc += len(content.split('\n'))
                except:
                    pass
        
        return {
            'total_files': total_files,
            'total_loc': total_loc,
            'languages': list(file_tree.keys()),
            'files_by_language': {lang: len(files) for lang, files in file_tree.items()},
            'repo_path': str(self.repo_path),
            'branch': self.branch,
            'url': self.repo_url
        }
    
    def cleanup(self):
        """Remove cloned repository from local storage."""
        if self.repo_path and self.repo_path.exists():
            subprocess.run(['rm', '-rf', str(self.repo_path)], check=True)
            print(f"Cleaned up repository at {self.repo_path}")


# Example usage
if __name__ == "__main__":
    # Test the connector
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("Please set GITHUB_TOKEN environment variable")
        exit(1)
    
    connector = GitHubConnector(token)
    
    # Connect to a sample repository
    result = connector.connect_repo(
        repo_url="https://github.com/octocat/Hello-World",
        branch="master"
    )
    
    print(json.dumps(result, indent=2))
    
    if result['status'] == 'success':
        # Get file tree
        file_tree = connector.get_file_tree()
        print("\nFile Tree:")
        print(json.dumps(file_tree, indent=2))
        
        # Get repo stats
        stats = connector.get_repo_stats()
        print("\nRepository Stats:")
        print(json.dumps(stats, indent=2))
        
        # Cleanup
        connector.cleanup()
