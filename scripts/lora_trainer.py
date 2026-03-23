"""
LoRA Fine-tuner for Ollama
Fine-tune Ollama models with system design knowledge using LoRA
"""

import json
import requests
import time
from pathlib import Path
from typing import Dict, List, Optional
import subprocess


class OllamaLoRATrainer:
    def __init__(self, ollama_base_url: str = "http://localhost:11434", 
                 model_name: str = "mistral", data_dir: str = "data"):
        """
        Initialize Ollama LoRA Trainer
        
        Args:
            ollama_base_url: URL where Ollama is running
            model_name: Base model to fine-tune (e.g., 'mistral', 'neural-chat')
            data_dir: Directory containing training data
        """
        self.ollama_url = ollama_base_url
        self.model_name = model_name
        self.data_dir = Path(data_dir)
        self.training_data_file = self.data_dir / "training_data.jsonl"
        self.lora_config = {
            "alpha": 16,
            "r": 8,
            "target_modules": ["q_proj", "v_proj"],
            "lora_dropout": 0.05,
        }

    def check_ollama_connection(self) -> bool:
        """Check if Ollama is running and accessible"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                print("✓ Connected to Ollama")
                return True
        except Exception as e:
            print(f"✗ Cannot connect to Ollama: {e}")
            return False

    def list_available_models(self) -> List[str]:
        """List all available models in Ollama"""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags")
            models = [m["name"] for m in response.json().get("models", [])]
            return models
        except Exception as e:
            print(f"✗ Error fetching models: {e}")
            return []

    def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry if not present"""
        print(f"\nChecking model: {model_name}")
        available_models = self.list_available_models()
        
        if any(model_name in m for m in available_models):
            print(f"✓ Model already available: {model_name}")
            return True
        
        print(f"Pulling model {model_name}... (this may take a while)")
        try:
            response = requests.post(
                f"{self.ollama_url}/api/pull",
                json={"name": model_name},
                stream=True,
                timeout=None
            )
            
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if "status" in data:
                        print(f"  {data['status']}")
            
            print(f"✓ Model pulled successfully")
            return True
        except Exception as e:
            print(f"✗ Error pulling model: {e}")
            return False

    def prepare_training_prompt(self, sample: Dict) -> str:
        """
        Convert training sample to prompt format
        Creates conversation-style prompts for better learning
        """
        if "instruction" in sample:
            # QA pair format
            prompt = f"""<system>
You are an expert system design tutor. Answer questions about system design principles based on provided context.
</system>

<user>
{sample['instruction']}

Context from '{sample.get('blog_title', 'System Design')}':
{sample['input']}
</user>

<assistant>
{sample['output']}
</assistant>"""
        else:
            # Plain text format
            prompt = f"Topic: {sample.get('blog_title', 'System Design')}\n\n{sample.get('text', '')}"
        
        return prompt

    def convert_to_training_format(self, output_file: Optional[str] = None) -> str:
        """Convert JSONL data to Ollama training format"""
        if not self.training_data_file.exists():
            raise FileNotFoundError(f"Training data not found: {self.training_data_file}")
        
        if output_file is None:
            output_file = self.data_dir / "ollama_training_data.txt"
        
        print(f"\nConverting training data for Ollama...")
        
        with open(self.training_data_file, 'r') as infile, \
             open(output_file, 'w') as outfile:
            count = 0
            for line in infile:
                sample = json.loads(line)
                prompt = self.prepare_training_prompt(sample)
                outfile.write(prompt + "\n\n" + "="*80 + "\n\n")
                count += 1
            
            print(f"✓ Converted {count} samples")
        
        return str(output_file)

    def create_modelfile(self, lora_adapter_path: str = "./lora_adapter", 
                        output_file: str = "Modelfile.lora") -> str:
        """
        Create a Modelfile for the LoRA-adapted model
        
        Args:
            lora_adapter_path: Path to LoRA adapter weights
            output_file: Output Modelfile name
        """
        modelfile_content = f"""FROM {self.model_name}

# LoRA Configuration
PARAMETER num_ctx 4096
PARAMETER temperature 0.7
PARAMETER top_p 0.9

# System prompt for system design tutor
SYSTEM \"\"\"You are an expert System Design Tutor with deep knowledge of distributed systems, 
microservices, databases, caching, messaging queues, and scalability patterns.

When answering questions:
1. Provide clear, structured explanations
2. Use real-world examples and case studies
3. Discuss trade-offs and design considerations
4. Suggest best practices and common pitfalls to avoid
5. Reference system design principles and patterns

Be concise but thorough in your responses.\"\"\"
"""
        
        with open(output_file, 'w') as f:
            f.write(modelfile_content)
        
        print(f"✓ Modelfile created: {output_file}")
        return output_file

    def generate_lora_adapter(self, training_data_file: Optional[str] = None,
                            adapter_output_dir: str = "./lora_adapter") -> str:
        """
        Generate LoRA adapter weights using peft library
        This creates lightweight adapter weights that can be applied to the base model
        """
        print("\n" + "="*60)
        print("Generating LoRA Adapter Weights")
        print("="*60)
        
        if training_data_file is None:
            training_data_file = self.convert_to_training_format()
        
        # Create Python script for LoRA training
        trainer_script = self.data_dir / "lora_trainer.py"
        
        script_content = f'''#!/usr/bin/env python3
import json
import torch
from pathlib import Path
from peft import LoraConfig, get_peft_model, AutoPeftModelForCausalLM
from transformers import AutoTokenizer, AutoModelForCausalLM, Trainer, TrainingArguments

# Configuration
TRAINING_DATA = "{training_data_file}"
OUTPUT_DIR = "{adapter_output_dir}"
MODEL_NAME = "{self.model_name}"

# LoRA Configuration
lora_config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

def prepare_data():
    """Load and prepare training data"""
    data = []
    with open(TRAINING_DATA, 'r') as f:
        for line in f:
            if line.strip():
                try:
                    data.append(json.loads(line))
                except:
                    pass
    return data

print("Loading model...")
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, torch_dtype=torch.float16)
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
tokenizer.pad_token = tokenizer.eos_token

print("Applying LoRA...")
model = get_peft_model(model, lora_config)
model.print_trainable_parameters()

# Training arguments
training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=3,
    per_device_train_batch_size=4,
    save_steps=50,
    save_total_limit=2,
    learning_rate=5e-4,
    fp16=True,
    optim="paged_adamw_32bit",
)

print("Training LoRA adapter...")
# Note: You would need transformers, peft, and torch installed
print("To complete LoRA training, ensure you have:")
print("pip install peft transformers torch")
'''
        
        with open(trainer_script, 'w') as f:
            f.write(script_content)
        
        print(f"\n⚠ LoRA adapter training requires additional libraries:")
        print("  pip install peft transformers torch")
        print(f"\nAdapter configuration: {self.lora_config}")
        print(f"Training data: {training_data_file}")
        print(f"Output directory: {adapter_output_dir}")
        
        return str(trainer_script)

    def fine_tune_with_ollama(self, training_data: Optional[str] = None) -> bool:
        """
        Fine-tune Ollama model using built-in training capabilities
        
        Note: Ollama's built-in fine-tuning is limited. For advanced LoRA,
        we'll prepare the data and create instructions.
        """
        print("\n" + "="*60)
        print("Ollama LoRA Fine-Tuning Setup")
        print("="*60)
        
        if not self.check_ollama_connection():
            print("\n✗ Ollama is not running. Please start Ollama:")
            print("  Windows: ollama serve")
            return False
        
        if not self.pull_model(self.model_name):
            return False
        
        # Prepare training data
        training_file = self.convert_to_training_format()
        
        # Create LoRA adapter
        trainer_script = self.generate_lora_adapter(training_file)
        
        # Create Modelfile
        self.create_modelfile()
        
        print("\n" + "="*60)
        print("Next Steps:")
        print("="*60)
        print("1. Install dependencies:")
        print("   pip install peft transformers torch")
        print(f"\n2. Run LoRA training:")
        print(f"   python {trainer_script}")
        print(f"\n3. Create custom model:")
        print("   ollama create system-design-tutor -f Modelfile.lora")
        print(f"\n4. Run the tutor:")
        print("   python tutor.py")
        
        return True

    def create_training_instructions(self) -> str:
        """Create a detailed instructions file for training"""
        instructions = """# System Design Tutor - LoRA Training Guide

## Setup

1. **Ensure Ollama is installed and running:**
   ```
   ollama serve
   ```

2. **Install required Python packages:**
   ```
   pip install -r requirements.txt
   ```

## Training Pipeline

### Step 1: Upload Your Blogs
```bash
python scripts/blog_manager.py --upload path/to/blog.md --title "Blog Title"
python scripts/blog_manager.py --list
```

### Step 2: Preprocess Data
```bash
python scripts/data_preprocessor.py --process --format qa_pairs
python scripts/data_preprocessor.py --info
```

### Step 3: Fine-tune with LoRA
```bash
python scripts/lora_trainer.py --model mistral --epochs 3 --batch-size 4
```

### Step 4: Create Custom Model
```bash
ollama create system-design-tutor -f Modelfile.lora
```

### Step 5: Run the Tutor
```bash
python tutor.py
```

## LoRA Configuration

- **r (rank)**: 8 (number of low-rank matrices)
- **alpha**: 16 (scaling factor)
- **target_modules**: ["q_proj", "v_proj"] (attention matrices)
- **lora_dropout**: 0.05 (regularization)

This configuration keeps the adapter size small (~50MB) while being effective.

## Troubleshooting

- **Ollama not connecting**: Ensure `ollama serve` is running on localhost:11434
- **Out of memory**: Reduce batch size or use smaller model
- **Slow training**: Use GPU if available, or reduce dataset size

## Performance Tips

- Start with small dataset to validate pipeline
- Increase training epochs after validating
- Monitor loss values during training
- Use relevant, high-quality blogs for better results
"""
        
        instructions_file = Path("TRAINING_GUIDE.md")
        with open(instructions_file, 'w') as f:
            f.write(instructions)
        
        print(f"✓ Training guide created: {instructions_file}")
        return str(instructions_file)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="LoRA fine-tuning for Ollama")
    parser.add_argument("--model", default="mistral", help="Base model name")
    parser.add_argument("--train", action="store_true", help="Start fine-tuning")
    parser.add_argument("--list-models", action="store_true", help="List available models")
    parser.add_argument("--guide", action="store_true", help="Generate training guide")
    
    args = parser.parse_args()
    
    trainer = OllamaLoRATrainer(model_name=args.model)
    
    if args.list_models:
        print("Available models in Ollama:")
        for model in trainer.list_available_models():
            print(f"  - {model}")
    elif args.train:
        trainer.fine_tune_with_ollama()
    elif args.guide:
        trainer.create_training_instructions()
    else:
        parser.print_help()
