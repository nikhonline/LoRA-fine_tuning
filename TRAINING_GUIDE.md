# System Design Tutor - LoRA Training Guide

Complete step-by-step guide for training your system design tutor.

## Prerequisites Checklist

- [ ] Windows/Mac/Linux OS
- [ ] Python 3.8+ installed
- [ ] Ollama installed ([download](https://ollama.ai))
- [ ] 8GB+ RAM (16GB+ recommended)
- [ ] GPU available (optional but recommended)

## Installation (Windows)

### 1. Install Python Dependencies

```powershell
# In the project directory
pip install -r requirements.txt
```

If you get permission issues:
```powershell
pip install --user -r requirements.txt
```

### 2. Start Ollama

Open a **new PowerShell/Command Prompt** and run:
```powershell
ollama serve
```

This starts the Ollama server on `localhost:11434`. Keep this window open.

### 3. Pull a Base Model

In another PowerShell/Command Prompt:
```powershell
# Quick model (good for testing)
ollama pull mistral

# OR more capable model (larger)
ollama pull neural-chat

# Check available models
ollama list
```

## Step-by-Step Training

### Step 1: Upload Your Blogs (10 minutes)

Prepare your system design blogs. Supported formats:
- `.md` (Markdown)
- `.txt` (Plain text)
- `.pdf` (PDF documents - will need pdf2text conversion)

Example blog structure:
```
my_system_design_blogs/
├── 01_database_design.md
├── 02_caching_patterns.txt
├── 03_distributed_systems.md
└── 04_api_design.md
```

Upload them:
```powershell
# Upload first blog
python scripts/blog_manager.py --upload "my_system_design_blogs/01_database_design.md" --title "Database Design"

# Upload more blogs
python scripts/blog_manager.py --upload "my_system_design_blogs/02_caching_patterns.txt" --title "Caching Patterns"

# List all uploaded blogs
python scripts/blog_manager.py --list
```

Expected output:
```
✓ Blog uploaded: Database Design
  Location: blogs/Database Design_20240319_120530.md

============================================================
Uploaded Blogs:
============================================================
[0] Database Design
    Uploaded: 2024-03-19T12:05:30
    Size: 12450 bytes
    Status: ○ Pending
```

### Step 2: Process Blogs into Training Data (5 minutes)

Convert your blogs into a format suitable for LoRA training:

```powershell
# Process all blogs
python scripts/data_preprocessor.py --process --format qa_pairs

# Check what was generated
python scripts/data_preprocessor.py --info
```

Expected output:
```
Processing: Database Design
✓ Processed 25 chunks

Processing: Caching Patterns
✓ Processed 18 chunks

📊 Statistics:
  Total blogs: 2
  Total chunks: 43
  Total tokens (estimated): 18,540
  Stats saved to: data/training_stats.json
```

**Output files created:**
- `data/training_data.jsonl` - Ready for training
- `data/training_stats.json` - Statistics

### Step 3: Prepare LoRA Training (5 minutes)

```powershell
# Generate LoRA configuration and training scripts
python scripts/lora_trainer.py --model mistral --train
```

This creates:
- `lora_adapter/` - Where weights will be saved
- `Modelfile.lora` - Config for custom model
- `data/lora_trainer.py` - Training script

### Step 4: Fine-Tune the Model (30-60 minutes depending on data size)

Option A: **If you have GPU and CUDA installed:**

```powershell
# Install GPU support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Run training
cd data
python lora_trainer.py
cd ..
```

Option B: **CPU-only (slower but works):**

```powershell
cd data
python lora_trainer.py
cd ..
```

Training output example:
```
Loading model...
Applying LoRA...
trainable params: 262,144 || all params: 7,241,482,240 || trainable%: 0.0036

Training LoRA adapter...
Epoch 1/3: 100%|████████| 43/43 [03:45<00:00, 5.23s/it]
Epoch 2/3: 100%|████████| 43/43 [03:42<00:00, 5.18s/it]
Epoch 3/3: 100%|████████| 43/43 [03:40<00:00, 5.15s/it]

✓ Training completed!
Model saved to: lora_adapter/
```

### Step 5: Create Custom Model in Ollama (2 minutes)

```powershell
# Create the fine-tuned model
ollama create system-design-tutor -f Modelfile.lora

# Verify it was created
ollama list
```

Output:
```
NAME                         ID              SIZE      MODIFIED
system-design-tutor          abc123def...   4.1 GB    2 minutes ago
mistral                      xyz789...     4.1 GB    2 hours ago
```

### Step 6: Run the Interactive Tutor! (Finally!)

```powershell
# Start interactive session
python scripts/tutor.py --interactive
```

You should see:
```
======================================================================
🎓 System Design Tutor - Interactive Session
======================================================================
Type your questions about system design.
Commands: 'save' to save session, 'quit' to exit

🤔 You: 
```

Try asking:
```
How would you design a URL shortener service?
```

The tutor will respond based on your uploaded blogs!

## Commands Cheat Sheet

### Blog Management
```powershell
# Upload
python scripts/blog_manager.py --upload <path> --title <name>

# List
python scripts/blog_manager.py --list

# View content
python scripts/blog_manager.py --view 0

# Delete
python scripts/blog_manager.py --delete 0
```

### Data Processing
```powershell
# Process
python scripts/data_preprocessor.py --process

# Info
python scripts/data_preprocessor.py --info
```

### Training
```powershell
# Setup training
python scripts/lora_trainer.py --train

# List models
python scripts/lora_trainer.py --list-models
```

### Tutor
```powershell
# Interactive
python scripts/tutor.py --interactive

# Single query
python scripts/tutor.py --query "Your question here"

# Bulk queries
python scripts/tutor.py --bulk questions.txt

# Load previous session
python scripts/tutor.py --load-session output/session_*.json
```

## What Happened During Training?

When you run `python lora_trainer.py`, here's what happens:

1. **Load Base Model** (mistral): 7.2B parameters
2. **Apply LoRA**: Add only 262K trainable parameters (~3.6% of total)
3. **Train Adapter**: Fine-tune only on your data
4. **Save Adapter**: Only ~50MB file saved to disk
5. **Merge (optional)**: Combine with base model for deployment

**Result:**
- ✅ Model now "understands" your system design blogs
- ✅ Responds with knowledge from your blogs
- ✅ Adapter is lightweight and portable

## Troubleshooting

### Error: "Cannot connect to Ollama"
**Solution:** Make sure Ollama server is running
```powershell
# In a separate terminal
ollama serve
```

### Error: "model not found"
**Solution:** Pull the model
```powershell
ollama pull mistral
```

### Training is very slow
**Solutions:**
- Reduce batch size: Edit `lora_trainer.py` line ~120
- Use smaller dataset: Use fewer blogs
- Install GPU support: Faster training

### Out of memory error
**Solutions:**
- Reduce batch_size from 4 to 2
- Use smaller model (mistral instead of neural-chat)
- Reduce num_train_epochs from 3 to 1

### Output folder permission denied
**Solution:**
```powershell
# Create output folder manually
mkdir output
```

## Performance Expectations

### Training Time (by GPU)
- **RTX 4090**: ~15 minutes
- **RTX 3060**: ~30 minutes
- **CPU (12-core)**: ~90 minutes

### Model Response Time
- **GPU**: 1-3 seconds
- **CPU**: 10-30 seconds
- **First response**: Usually slower (model loading)

### Quality Factors
- More blogs = better results
- High-quality content = better results
- More epochs = better but slower
- Larger rank (r) = better but slower

## Next Steps After Training

### Option 1: Keep Using Locally
```powershell
python scripts/tutor.py --interactive
```

### Option 2: Export Model
```powershell
ollama show system-design-tutor > model_config.txt
```

### Option 3: Integrate with Other Applications
```python
from scripts.tutor import SystemDesignTutor

tutor = SystemDesignTutor(model_name="system-design-tutor")
response = tutor.query("Your question")
```

## Tips for Best Results

1. **Blog Quality**: Use detailed, technical blogs
2. **Blog Variety**: Cover different topics (DB, caching, APIs, etc.)
3. **Chunking**: System automatically chunks text - works best
4. **Training Time**: More epochs = better (try 5 if you have time)
5. **Model Selection**: Mistral is good balance of speed/quality

## Advanced: Custom Fine-tuning

Edit `data/lora_trainer.py` to adjust:

```python
# Adjust these values:
lora_config = LoraConfig(
    r=8,              # Increase to 16 for better quality (slower)
    lora_alpha=16,    # Adjust scaling
    lora_dropout=0.05, # Add more dropout for regularization
)

training_args = TrainingArguments(
    num_train_epochs=3,              # Increase for better results
    per_device_train_batch_size=4,   # Reduce if out of memory
    learning_rate=5e-4,              # Lower for slower but stable training
)
```

## Learning Resources

- [LoRA: Low-Rank Adaptation Paper](https://arxiv.org/abs/2106.09685)
- [PEFT Library Docs](https://huggingface.co/docs/peft)
- [Ollama Documentation](https://ollama.ai)
- [System Design Primer](https://github.com/donnemartin/system-design-primer)

---

**You're all set! Start with Step 1 and follow through. Good luck! 🚀**
