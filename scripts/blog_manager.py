"""
Blog Manager - Upload and manage system design blogs
Handles organizing, validating, and preparing blogs for training
"""

import os
import shutil
from pathlib import Path
from datetime import datetime
import json


class BlogManager:
    def __init__(self, blogs_dir="blogs", data_dir="data"):
        self.blogs_dir = Path(blogs_dir)
        self.data_dir = Path(data_dir)
        self.blogs_dir.mkdir(exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
        self.metadata_file = self.data_dir / "blog_metadata.json"
        self.load_metadata()

    def load_metadata(self):
        """Load existing metadata about blogs"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {"blogs": []}

    def save_metadata(self):
        """Save metadata to disk"""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)

    def upload_blog(self, file_path, blog_title=None):
        """
        Upload a blog file (txt, md, pdf, etc.)
        
        Args:
            file_path: Path to the blog file
            blog_title: Optional custom title for the blog
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if blog_title is None:
            blog_title = file_path.stem
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest_filename = f"{blog_title}_{timestamp}{file_path.suffix}"
        dest_path = self.blogs_dir / dest_filename
        
        # Copy file
        shutil.copy2(file_path, dest_path)
        
        # Update metadata
        blog_entry = {
            "id": len(self.metadata["blogs"]),
            "title": blog_title,
            "filename": dest_filename,
            "original_filename": file_path.name,
            "upload_date": datetime.now().isoformat(),
            "file_size": os.path.getsize(dest_path),
            "processed": False
        }
        self.metadata["blogs"].append(blog_entry)
        self.save_metadata()
        
        print(f"✓ Blog uploaded: {blog_title}")
        print(f"  Location: {dest_path}")
        return blog_entry

    def list_blogs(self):
        """List all uploaded blogs"""
        if not self.metadata["blogs"]:
            print("No blogs uploaded yet.")
            return []
        
        print("\n" + "="*60)
        print("Uploaded Blogs:")
        print("="*60)
        for blog in self.metadata["blogs"]:
            status = "✓ Processed" if blog["processed"] else "○ Pending"
            print(f"[{blog['id']}] {blog['title']}")
            print(f"    Uploaded: {blog['upload_date']}")
            print(f"    Size: {blog['file_size']} bytes")
            print(f"    Status: {status}\n")
        
        return self.metadata["blogs"]

    def delete_blog(self, blog_id):
        """Delete a blog by ID"""
        for blog in self.metadata["blogs"]:
            if blog["id"] == blog_id:
                file_path = self.blogs_dir / blog["filename"]
                if file_path.exists():
                    os.remove(file_path)
                self.metadata["blogs"].remove(blog)
                self.save_metadata()
                print(f"✓ Blog deleted: {blog['title']}")
                return True
        
        print(f"✗ Blog with ID {blog_id} not found")
        return False

    def get_blog_content(self, blog_id):
        """Get content of a specific blog"""
        for blog in self.metadata["blogs"]:
            if blog["id"] == blog_id:
                file_path = self.blogs_dir / blog["filename"]
                if file_path.exists():
                    with open(file_path, 'r', encoding='utf-8') as f:
                        return f.read()
        return None

    def export_blogs_list(self, output_file="blogs_list.txt"):
        """Export list of all blogs to a file"""
        with open(output_file, 'w') as f:
            for blog in self.metadata["blogs"]:
                f.write(f"Title: {blog['title']}\n")
                f.write(f"Uploaded: {blog['upload_date']}\n")
                f.write(f"Size: {blog['file_size']} bytes\n")
                f.write("-" * 40 + "\n")
        
        print(f"✓ Blog list exported to: {output_file}")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage system design blogs")
    parser.add_argument("--upload", type=str, help="Upload a blog file")
    parser.add_argument("--title", type=str, help="Title for the blog (optional)")
    parser.add_argument("--list", action="store_true", help="List all blogs")
    parser.add_argument("--delete", type=int, help="Delete blog by ID")
    parser.add_argument("--view", type=int, help="View blog content by ID")
    
    args = parser.parse_args()
    
    manager = BlogManager()
    
    if args.upload:
        manager.upload_blog(args.upload, args.title)
    elif args.list:
        manager.list_blogs()
    elif args.delete is not None:
        manager.delete_blog(args.delete)
    elif args.view is not None:
        content = manager.get_blog_content(args.view)
        if content:
            print(content)
        else:
            print(f"Blog with ID {args.view} not found")
    else:
        parser.print_help()
