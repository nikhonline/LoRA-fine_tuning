"""
Utility functions for the System Design Tutor project
"""

import json
from pathlib import Path
from typing import List, Dict, Optional


def load_training_data(data_file: str = "data/training_data.jsonl") -> List[Dict]:
    """Load training data from JSONL file"""
    data = []
    with open(data_file, 'r') as f:
        for line in f:
            data.append(json.loads(line))
    return data


def get_data_statistics(data_file: str = "data/training_data.jsonl") -> Dict:
    """Get statistics about training data"""
    data = load_training_data(data_file)
    
    total_samples = len(data)
    total_chars = sum(len(str(sample)) for sample in data)
    
    blogs = set()
    if data and "blog_title" in data[0]:
        blogs = {sample.get("blog_title") for sample in data}
    
    return {
        "total_samples": total_samples,
        "total_characters": total_chars,
        "avg_chars_per_sample": total_chars // total_samples if total_samples > 0 else 0,
        "unique_blogs": len(blogs),
        "blogs": list(blogs)
    }


def create_sample_blog(output_file: str = "sample_blog.md") -> str:
    """Create a sample blog for testing"""
    content = """# System Design: Building Scalable Databases

## Introduction
When designing large-scale systems, database design is crucial for handling millions of requests per second.

## Key Concepts

### Replication
Database replication ensures data availability by copying data across multiple servers:
- Master-Slave: One primary server handles writes, replicas handle reads
- Multi-Master: Multiple servers can handle writes
- Trade-off: Consistency vs Availability

### Sharding
Sharding distributes data across multiple database instances:
- Hash-based: Use hash function to route data
- Range-based: Use key ranges to distribute
- Directory-based: Maintain lookup table

### Consistency Models
- Strong Consistency: All reads see latest writes (like transactions)
- Eventual Consistency: Reads may see stale data temporarily (like cache)
- Choose based on use case requirements

### Indexing
Indexes speed up queries but slow down writes:
- B-Tree: Balanced tree structure
- Hash: Fast for equality searches
- Composite: Index multiple columns

## Real-world Example: Twitter's Database

Twitter handles millions of tweets per second using:
1. Cassandra for time-series data (write-heavy)
2. Replication for availability
3. Consistent hashing for sharding
4. Caching layer with Redis

Result: 99.99% uptime, sub-millisecond response times

## Best Practices

1. **Denormalization**: Store related data together to reduce joins
2. **Archiving**: Move old data to cold storage
3. **Monitoring**: Track slow queries and latency
4. **Backup**: Regular backups for disaster recovery
5. **Testing**: Load testing before production

## Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| Hot shards | Use consistent hashing, rebalance |
| Replication lag | Use read-after-write consistency |
| Cascade failures | Use circuit breakers, timeouts |
| Data corruption | Use checksums, regular backups |

## Conclusion
Choosing the right database design depends on your specific requirements.
Consider read/write ratios, latency requirements, and failure scenarios.
"""
    
    with open(output_file, 'w') as f:
        f.write(content)
    
    return output_file


def verify_setup() -> Dict[str, bool]:
    """Verify that the project is properly set up"""
    checks = {
        "blogs_folder": Path("blogs").exists(),
        "data_folder": Path("data").exists(),
        "scripts_folder": Path("scripts").exists(),
        "blog_manager": Path("scripts/blog_manager.py").exists(),
        "data_preprocessor": Path("scripts/data_preprocessor.py").exists(),
        "lora_trainer": Path("scripts/lora_trainer.py").exists(),
        "tutor": Path("scripts/tutor.py").exists(),
    }
    
    return checks


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Utility functions")
    parser.add_argument("--verify", action="store_true", help="Verify project setup")
    parser.add_argument("--stats", action="store_true", help="Show data statistics")
    parser.add_argument("--create-sample", action="store_true", help="Create sample blog")
    
    args = parser.parse_args()
    
    if args.verify:
        checks = verify_setup()
        print("\n✓ Setup Verification:")
        for check, result in checks.items():
            status = "✓" if result else "✗"
            print(f"  {status} {check}")
    
    elif args.stats:
        try:
            stats = get_data_statistics()
            print("\n📊 Data Statistics:")
            for key, value in stats.items():
                if key != "blogs":
                    print(f"  {key}: {value}")
        except FileNotFoundError:
            print("✗ Training data not found. Run data_preprocessor.py first.")
    
    elif args.create_sample:
        file = create_sample_blog()
        print(f"✓ Sample blog created: {file}")
    
    else:
        parser.print_help()
