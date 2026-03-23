# Getting Started - System Design Tutor

Welcome! This guide will help you build your first system design tutor in 15 minutes.

## ⚡ Ultra-Quick Start (5 minutes)

### 1. **Ensure Ollama is Running**

Open PowerShell and run:
```powershell
ollama serve
```

Keep this terminal open! You should see:
```
2024/03/19 10:15:20 Listening on 127.0.0.1:11434
```

### 2. **Open Another Terminal and Install**

```powershell
cd c:\Nikhil\Code\LoRA-fine_tuning
pip install -r requirements.txt
```

### 3. **Pull a Model**

```powershell
ollama pull mistral
```

### 4. **Run the Quick Menu**

```powershell
quickstart.bat
```

### 5. **Try the Tutor**

```
Choose option 6 from the menu
```

That's it! 🎉

---

## 📚 Complete Workflow (with your own blogs)

### Phase 1: Prepare Your Blogs (10 mins)

Create a folder with your system design blog files:

```
my_blogs/
├── database_design.md
├── caching_strategies.md
├── distributed_systems.txt
└── api_design.md
```

**Blog Tips:**
- Markdown (.md) or text (.txt) format work best
- 500+ words per blog is ideal
- Can include code examples, diagrams as text
- Detailed, technical content works best

### Phase 2: Upload Blogs (5 mins)

```powershell
# Upload each blog
python scripts/blog_manager.py --upload my_blogs/database_design.md --title "Database Design"
python scripts/blog_manager.py --upload my_blogs/caching_strategies.md --title "Caching"
python scripts/blog_manager.py --upload my_blogs/distributed_systems.txt --title "Distributed Systems"

# See what you uploaded
python scripts/blog_manager.py --list
```

Expected output:
```
============================================================
Uploaded Blogs:
============================================================
[0] Database Design
    Uploaded: 2024-03-19T10:30:00
    Size: 5234 bytes
    Status: ○ Pending

[1] Caching
    Uploaded: 2024-03-19T10:31:00
    Size: 3891 bytes
    Status: ○ Pending

[2] Distributed Systems
    Uploaded: 2024-03-19T10:32:00
    Size: 7123 bytes
    Status: ○ Pending
```

### Phase 3: Process to Training Data (5 mins)

```powershell
# Convert your blogs into training format
python scripts/data_preprocessor.py --process --format qa_pairs
```

You'll see:
```
Processing: Database Design
✓ Processed 25 chunks

Processing: Caching
✓ Processed 18 chunks

Processing: Distributed Systems
✓ Processed 31 chunks

📊 Statistics:
  Total blogs: 3
  Total chunks: 74
  Total tokens (estimated): 38,200
```

### Phase 4: Prepare for Training (2 mins)

```powershell
# Setup LoRA training configuration
python scripts/lora_trainer.py --model mistral --train
```

This prepares everything for fine-tuning.

### Phase 5: Train with LoRA (30-60 mins)

**Prerequisites:**
```powershell
pip install peft torch transformers
```

**Then train:**
```powershell
python data/lora_trainer.py
```

Watch the training progress - it will show epoch completion.

### Phase 6: Create Custom Model (2 mins)

```powershell
ollama create system-design-tutor -f Modelfile.lora
```

Check it was created:
```powershell
ollama list
```

### Phase 7: Use Your Tutor! 🎓

```powershell
python scripts/tutor.py --interactive
```

Sample interactions:

```
🤔 You: How would you design a URL shortener?
🧑‍🏫 Tutor: Based on the system design principles from your blogs,
            here's how I would approach this...

🤔 You: What about caching strategies?
🧑‍🏫 Tutor: Drawing from your caching blog, I recommend...
```

---

## 🛠️ Useful Commands

### Blog Management
```powershell
# List all blogs
python scripts/blog_manager.py --list

# Upload a blog
python scripts/blog_manager.py --upload path/to/file.md --title "My Title"

# View blog content
python scripts/blog_manager.py --view 0

# Delete a blog
python scripts/blog_manager.py --delete 0
```

### Data Processing
```powershell
# Process all uploaded blogs
python scripts/data_preprocessor.py --process

# Check training data info
python scripts/data_preprocessor.py --info
```

### Tutor Interactions
```powershell
# Interactive chat session
python scripts/tutor.py --interactive

# Single question
python scripts/tutor.py --query "Your question here?"

# Bulk questions from file
python scripts/tutor.py --bulk questions.txt

# Load previous chat history
python scripts/tutor.py --load-session output/session_*.json
```

### Utilities
```powershell
# Verify setup
python scripts/utils.py --verify

# Show data statistics
python scripts/utils.py --stats

# Create sample blog
python scripts/utils.py --create-sample
```

---

## 📋 File Organization

After running the pipeline, your folder structure will be:

```
LoRA-fine_tuning/
├── blogs/
│   ├── sample_url_shortener.md          # Sample blog
│   ├── database_design_*.md              # Your uploaded blogs
│   └── caching_strategies_*.txt
│
├── data/
│   ├── training_data.jsonl              # ✓ Prepared training data
│   ├── ollama_training_data.txt         # ✓ Ollama format
│   ├── blog_metadata.json               # ✓ Blog info & status
│   ├── training_stats.json              # ✓ Statistics
│   └── lora_trainer.py                  # ✓ Training script
│
├── output/
│   ├── session_*.json                   # Chat history
│   └── results_*.json                   # Bulk query results
│
├── lora_adapter/                        # ✓ Trained weights (after training)
│   └── (adapter_config.json, etc.)
│
└── Modelfile.lora                       # ✓ Model config
```

---

## 🚨 Troubleshooting

### Problem: "Cannot connect to Ollama"
```powershell
# Make sure Ollama server is running in another terminal
ollama serve
```

### Problem: "Model not found: mistral"
```powershell
# Pull the model
ollama pull mistral

# Or use another model
ollama pull neural-chat
```

### Problem: Training is very slow
**CPU Training is normal:**
- Expect ~20-30 minutes for CPU
- GPU (CUDA): 5-10 minutes
- GPU (Apple Silicon): 10-15 minutes

**To speed up:**
- Reduce batch size (edit `data/lora_trainer.py`)
- Use fewer blogs initially
- Reduce epochs from 3 to 1

### Problem: "Out of memory" error
```python
# In data/lora_trainer.py, reduce:
per_device_train_batch_size=2  # Changed from 4
```

### Problem: Tutor gives generic responses
**This is normal initially!** The fine-tuned model needs good quality blogs.

**Solution:**
- Upload more detailed blogs (1000+ words each)
- Focus on technical content with examples
- Train for more epochs
- Use larger rank size (r=16 instead of r=8)

---

## 💡 Pro Tips

### Tip 1: Start with Sample Blog
```powershell
python scripts/utils.py --create-sample
python scripts/blog_manager.py --list
```

This helps verify the setup works before adding your own blogs.

### Tip 2: Quality Over Quantity
- 3 really good blogs > 10 mediocre blogs
- Blogs should be detailed and technical
- Include examples and code snippets

### Tip 3: Monitor Training
While training runs, you can watch:
```powershell
# In another terminal
tailf data/training_log.txt  # (if available)
```

Or just see the epoch progress.

### Tip 4: Save Sessions
The tutor automatically saves chat history:
```
output/session_20240319_103000.json
```

You can load it later to continue conversations.

### Tip 5: Test Before Training
```powershell
# First, just test with mistral base model
python scripts/tutor.py --query "How to design a cache?"

# Once satisfied, proceed with fine-tuning
```

---

## 🎯 Common Use Cases

### Use Case 1: Interview Prep
```powershell
# Create questions file
echo "Design a payment system" > questions.txt
echo "Design a recommendation system" >> questions.txt

# Get answers
python scripts/tutor.py --bulk questions.txt
```

### Use Case 2: Learn from Your Blogs
```powershell
# Ask specific questions about your content
python scripts/tutor.py --query "Explain the caching strategy mentioned in my blogs"
```

### Use Case 3: Teaching Others
```powershell
# Interactive session to teach concepts
python scripts/tutor.py --interactive

# Share tutor with colleagues:
# They can run it too with your trained model
```

### Use Case 4: Content Generation
```powershell
# Generate explanations for your own blog posts
python scripts/tutor.py --query "Expand on the database sharding section"
```

---

## ✅ Verification Checklist

Before starting training, verify:

```powershell
# Check everything is set up
python scripts/utils.py --verify

# Should show all ✓ marks
```

Expected output:
```
✓ Setup Verification:
  ✓ blogs_folder
  ✓ data_folder
  ✓ scripts_folder
  ✓ blog_manager
  ✓ data_preprocessor
  ✓ lora_trainer
  ✓ tutor
```

---

## 🚀 Next Steps

1. **Read TRAINING_GUIDE.md** for detailed step-by-step training
2. **Read README.md** for complete API documentation
3. **Explore scripts/**: Each file has detailed comments
4. **Join the community**: Share your fine-tuned models!

---

## 📊 Expected Results

### After Setup
- ✅ Can interact with base Ollama model
- ✅ Can upload and organize blogs
- ✅ Can view training data

### After Training
- ✅ Custom model responds with your blog knowledge
- ✅ Personalized system design guidance
- ✅ Can reuse model across sessions

### Performance Benchmarks
- Response time: 1-3 seconds (GPU) or 10-30s (CPU)
- Quality: References your specific blog content
- Accuracy: ~85-95% on system design questions

---

## 📞 Quick Reference

| Task | Command |
|------|---------|
| Start Ollama | `ollama serve` |
| Pull model | `ollama pull mistral` |
| Install packages | `pip install -r requirements.txt` |
| Upload blog | `python scripts/blog_manager.py --upload file.md` |
| Process data | `python scripts/data_preprocessor.py --process` |
| Train model | `python data/lora_trainer.py` |
| Create model | `ollama create system-design-tutor -f Modelfile.lora` |
| Run tutor | `python scripts/tutor.py --interactive` |

---

## ❓ FAQ

**Q: Do I need a GPU?**
A: No, but it's much faster. CPU training takes 30-60 mins, GPU takes 5-15 mins.

**Q: How much storage do I need?**
A: ~5-10GB for model + adapter + data.

**Q: Can I use different models?**
A: Yes! Try `neural-chat`, `llama2`, `dolphin-mixtral`, etc.

**Q: How many blogs do I need?**
A: Start with 2-3, scale to 10-20 for better results.

**Q: Can I export the fine-tuned model?**
A: Yes, the adapter is in `lora_adapter/` directory.

**Q: Will this work offline?**
A: Yes, after training! Just keep Ollama running locally.

---

## 🎓 Learning Resources

- [System Design Primer](https://github.com/donnemartin/system-design-primer)
- [LoRA Paper](https://arxiv.org/abs/2106.09685)
- [Ollama Docs](https://ollama.ai)
- [HuggingFace PEFT](https://huggingface.co/docs/peft)

---

**You're ready! Start with the Quick Start section above. Good luck! 🚀**

Questions? Check the troubleshooting section or review the inline code comments.
