"""
Data Preprocessor - Convert blogs to training format for LoRA
Prepares data for fine-tuning with system design knowledge
"""

import json
import re
from pathlib import Path
from typing import List, Dict
from blog_manager import BlogManager


class DataPreprocessor:
    def __init__(self, data_dir="data", output_file="training_data.jsonl"):
        self.data_dir = Path(data_dir)
        self.output_file = self.data_dir / output_file
        self.blog_manager = BlogManager()
        self.training_data = []

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep punctuation
        text = re.sub(r'[\x00-\x1f]', '', text)
        return text.strip()

    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """
        Split text into overlapping chunks for better context
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk (in words)
            overlap: Overlap between chunks (in words)
        
        Returns:
            List of text chunks
        """
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = ' '.join(words[i:i + chunk_size])
            if len(chunk.split()) > 50:  # Only keep meaningful chunks
                chunks.append(chunk)
        
        return chunks

    def create_training_pairs(self, text: str, blog_title: str) -> List[Dict]:
        """
        Create question-answer pairs from blog content
        Useful for tutor-style interactions
        """
        pairs = []
        chunks = self.chunk_text(text)
        
        for i, chunk in enumerate(chunks):
            # Create a tutoring prompt
            pair = {
                "instruction": f"Based on system design principles from '{blog_title}', explain this topic",
                "input": chunk[:100] + "...",  # First 100 chars as context
                "output": chunk,
                "blog_title": blog_title,
                "chunk_index": i
            }
            pairs.append(pair)
        
        return pairs

    def process_blogs(self, output_format: str = "qa_pairs") -> Dict:
        """
        Process all uploaded blogs into training format
        
        Args:
            output_format: 'qa_pairs' or 'plain_text'
        
        Returns:
            Statistics about processed data
        """
        stats = {
            "total_blogs": 0,
            "total_chunks": 0,
            "total_tokens": 0,
            "blogs_processed": []
        }
        
        for blog in self.blog_manager.metadata["blogs"]:
            if blog["processed"]:
                print(f"⊘ Skipping already processed: {blog['title']}")
                continue
            
            print(f"\nProcessing: {blog['title']}")
            content = self.blog_manager.get_blog_content(blog["id"])
            
            if not content:
                print(f"✗ Could not read content for {blog['title']}")
                continue
            
            # Clean text
            content = self.clean_text(content)
            
            if output_format == "qa_pairs":
                pairs = self.create_training_pairs(content, blog["title"])
                self.training_data.extend(pairs)
                stats["total_chunks"] += len(pairs)
            else:
                # Plain text format
                chunks = self.chunk_text(content)
                for chunk in chunks:
                    self.training_data.append({
                        "text": chunk,
                        "blog_title": blog["title"]
                    })
                stats["total_chunks"] += len(chunks)
            
            # Count tokens (rough estimate: 1 word ≈ 1.3 tokens)
            token_count = int(len(content.split()) * 1.3)
            stats["total_tokens"] += token_count
            
            stats["blogs_processed"].append({
                "title": blog["title"],
                "chunks": len(pairs) if output_format == "qa_pairs" else len(chunks),
                "tokens": token_count
            })
            
            # Mark as processed
            blog["processed"] = True
            self.blog_manager.save_metadata()
            
            print(f"✓ Processed {len(pairs) if output_format == 'qa_pairs' else len(chunks)} chunks")
        
        stats["total_blogs"] = len(stats["blogs_processed"])
        return stats

    def save_training_data(self) -> str:
        """Save training data to JSONL format"""
        with open(self.output_file, 'w', encoding='utf-8') as f:
            for item in self.training_data:
                json.dump(item, f, ensure_ascii=False)
                f.write('\n')
        
        print(f"\n✓ Training data saved to: {self.output_file}")
        print(f"  Total samples: {len(self.training_data)}")
        return str(self.output_file)

    def save_training_stats(self, stats: Dict):
        """Save processing statistics"""
        stats_file = self.data_dir / "training_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n📊 Statistics:")
        print(f"  Total blogs: {stats['total_blogs']}")
        print(f"  Total chunks: {stats['total_chunks']}")
        print(f"  Total tokens (estimated): {stats['total_tokens']:,}")
        print(f"  Stats saved to: {stats_file}")

    def get_training_data_info(self) -> Dict:
        """Get information about prepared training data"""
        if not self.output_file.exists():
            return {"error": "No training data found"}
        
        count = 0
        with open(self.output_file, 'r') as f:
            for line in f:
                count += 1
        
        return {
            "file": str(self.output_file),
            "samples": count,
            "format": "JSONL"
        }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Prepare blogs for LoRA training")
    parser.add_argument("--process", action="store_true", help="Process all blogs")
    parser.add_argument("--format", choices=["qa_pairs", "plain_text"], default="qa_pairs", 
                        help="Output format")
    parser.add_argument("--info", action="store_true", help="Show training data info")
    
    args = parser.parse_args()
    
    processor = DataPreprocessor()
    
    if args.process:
        stats = processor.process_blogs(args.format)
        processor.save_training_data()
        processor.save_training_stats(stats)
    elif args.info:
        info = processor.get_training_data_info()
        print(json.dumps(info, indent=2))
    else:
        parser.print_help()
