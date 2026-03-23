# System Design Tutor - LoRA Fine-Tuning Platform

A complete system for building a personalized **System Design Tutor** using **LoRA (Low-Rank Adaptation)** fine-tuning with **Ollama**.

## 🎯 Project Overview

This system allows you to:
- ✅ Upload your system design blogs
- ✅ Preprocess and convert blogs into training data
- ✅ Fine-tune an Ollama LLM using LoRA
- ✅ Query the fine-tuned model interactively for system design guidance

## 📋 Project Structure

```
LoRA-fine_tuning/
├── blogs/                      # Upload your blogs here
│   └── (your blog files)
├── data/                       # Processed training data
│   ├── training_data.jsonl
│   ├── blog_metadata.json
│   └── training_stats.json
├── models/                     # LoRA adapter weights
├── scripts/                    # Main scripts
│   ├── blog_manager.py        # Upload and manage blogs
│   ├── data_preprocessor.py   # Convert blogs to training data
│   ├── lora_trainer.py        # Fine-tune with LoRA
│   └── tutor.py               # Interactive tutor interface
├── output/                     # Session logs and results
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### 1. Prerequisites

**Install Ollama:**
- Download from [ollama.ai](https://ollama.ai)
- Run: `ollama serve` (keeps Ollama running)

**Clone/Setup Project:**
```bash
cd c:\Nikhil\Code\LoRA-fine_tuning
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Upload Your Blogs

Create a folder with your system design blogs (markdown, txt, or PDF):

```bash
# Upload a single blog
python scripts/blog_manager.py --upload path/to/blog.md --title "Distributed Systems"

# List all blogs
python scripts/blog_manager.py --list

# View a blog
python scripts/blog_manager.py --view 0
```

### 4. Preprocess Data

Convert blogs into training format:

```bash
# Process all blogs
python scripts/data_preprocessor.py --process --format qa_pairs

# Check training data info
python scripts/data_preprocessor.py --info
```

### 5. Fine-Tune with LoRA

```bash
# Setup and prepare LoRA training
python scripts/lora_trainer.py --model mistral --train

# For actual training with PEFT library:
pip install peft
python scripts/lora_trainer.py --model mistral --train
```

### 6. Run Interactive Tutor

```bash
# Start interactive session
python scripts/tutor.py --interactive

# Query a single question
python scripts/tutor.py --query "How to design a highly scalable database?"

# Process bulk questions
python scripts/tutor.py --bulk questions.txt
```

## 📚 Complete Workflow Example

### Step 1: Organize Your Blogs

Place your system design blogs in a folder:
```
my_blogs/
├── database_design.md
├── caching_strategies.txt
├── microservices.md
└── messaging_queues.md
```

### Step 2: Upload Blogs

```bash
python scripts/blog_manager.py --upload my_blogs/database_design.md --title "Database Design Patterns"
python scripts/blog_manager.py --upload my_blogs/caching_strategies.txt --title "Caching Strategies"
python scripts/blog_manager.py --upload my_blogs/microservices.md --title "Microservices Architecture"
python scripts/blog_manager.py --upload my_blogs/messaging_queues.md --title "Message Queue Patterns"

# Verify
python scripts/blog_manager.py --list
```

### Step 3: Generate Training Data

```bash
# Process all blogs into QA pairs
python scripts/data_preprocessor.py --process --format qa_pairs

# View statistics
python scripts/data_preprocessor.py --info
```

### Step 4: Train with LoRA

```bash
# Install additional requirements if needed
pip install peft transformers

# Prepare LoRA training
python scripts/lora_trainer.py --model mistral --train

# Run training (if GPU available)
python data/lora_trainer.py
```

### Step 5: Create Custom Model

```bash
# Create your custom model in Ollama
ollama create system-design-tutor -f Modelfile.lora
```

### Step 6: Use the Tutor

```bash
# Interactive mode
python scripts/tutor.py --interactive

# Example interaction:
# You: How would you design a URL shortener?
# Tutor: [Detailed system design explanation based on your blogs]
```

## 🔧 Configuration

### LoRA Parameters (in `scripts/lora_trainer.py`)

```python
self.lora_config = {
    "alpha": 16,           # Scaling factor (higher = more influence)
    "r": 8,               # Rank (lower = smaller adapter, ~50MB)
    "target_modules": ["q_proj", "v_proj"],  # Attention heads
    "lora_dropout": 0.05,  # Regularization
}
```

### Model Options

Available Ollama models:
- `mistral` - Fast, good for general tasks
- `neural-chat` - Optimized for conversations
- `llama2` - Powerful, more memory needed
- `dolphin-mixtral` - Very capable

```bash
python scripts/lora_trainer.py --model neural-chat --train
```

## 📊 Output Files

After processing, check these files:

- **`data/training_data.jsonl`** - Formatted training data
- **`data/blog_metadata.json`** - Blog information and status
- **`data/training_stats.json`** - Processing statistics
- **`output/session_*.json`** - Chat history from sessions
- **`output/results_*.json`** - Bulk query results

## 🤖 Usage Examples

### Query System Design Questions

```python
from scripts.tutor import SystemDesignTutor

tutor = SystemDesignTutor()

# Single query
response = tutor.query("Design a scalable social media feed system")
print(response)

# Chat with history
tutor.chat("What are the key components?")
tutor.chat("How would we handle failures?")
tutor.save_session()
```

### Bulk Processing

Create `questions.txt`:
```
How to design a URL shortener?
Design a system for real-time notifications
Explain database sharding strategies
What's the difference between SQL and NoSQL?
```

Then run:
```bash
python scripts/tutor.py --bulk questions.txt
```

## ⚙️ Troubleshooting

### "Cannot connect to Ollama"
```bash
# Make sure Ollama is running
ollama serve
```

### "Model not found"
```bash
# Pull the model first
ollama pull mistral
```

### Out of Memory Errors
- Reduce batch size in training
- Use a smaller model (mistral vs llama2)
- Reduce dataset size

### Slow Training
- Use GPU instead of CPU (CUDA/MPS)
- Reduce number of training epochs
- Use smaller context window

## 📈 Performance Tips

1. **Start Small**: Test with 2-3 blogs first
2. **Quality Over Quantity**: Fewer high-quality blogs > many low-quality ones
3. **Chunk Size**: Adjust chunk sizes in `data_preprocessor.py` based on content
4. **Model Selection**: Smaller models train faster
5. **Hardware**: GPU training is much faster than CPU

## 🔄 Advanced: Custom System Prompts

Edit system prompts in `tutor.py`:

```python
custom_prompt = """You are a System Design expert specialized in...
Your responses should focus on...
Always mention trade-offs...
"""

response = tutor.query(question, system_prompt=custom_prompt)
```

## 📖 Understanding LoRA

**LoRA (Low-Rank Adaptation)** is a technique that:
- Keeps the base model frozen
- Adds small adapter modules (low-rank matrices)
- Results in ~50MB adapters vs GBs for full fine-tuning
- Much faster training with similar results

Benefits:
- ✅ Fast training (~1 hour vs days)
- ✅ Small model size (~50MB vs 4GB+)
- ✅ Can stack multiple LoRA adapters
- ✅ Easy to deploy and switch

## 🤝 Contributing

Improvements welcome! Areas for enhancement:
- [ ] Web UI for the tutor
- [ ] Vector database for semantic search
- [ ] A/B testing different models
- [ ] Automatic blog fetching from URLs
- [ ] Export fine-tuned models for external use

## 📝 License

MIT License - feel free to use for personal and commercial projects

## 🎓 Learning Resources

- [LoRA Paper](https://arxiv.org/abs/2106.09685)
- [Ollama Docs](https://ollama.ai)
- [PEFT Library](https://github.com/huggingface/peft)
- [System Design Interview Guide](https://github.com/donnemartin/system-design-primer)

---

**Happy Tutoring! 🚀**

For questions or issues, check the troubleshooting section or review the script comments.
