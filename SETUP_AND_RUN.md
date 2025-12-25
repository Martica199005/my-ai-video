# Setup and Run Guide

## ✅ Current Status

**Good News**: All dependencies ARE installed in your virtual environment `myenv`!

**The Issue**: Your IDE (VS Code/Cursor) needs to be configured to use the virtual environment.

---

## 🔧 Fix the IDE Errors (5 Steps)

### Step 1: Reload VS Code/Cursor Window
After I create the `.vscode/settings.json` file, you need to:
- **Press**: `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows/Linux)
- **Type**: "Reload Window"
- **Press**: Enter

This will make the IDE recognize the virtual environment.

### Step 2: Select Python Interpreter
- **Press**: `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows/Linux)
- **Type**: "Python: Select Interpreter"
- **Choose**: `./myenv/bin/python` (the one in your project folder)

### Step 3: Verify
The errors should disappear! If they don't, restart VS Code/Cursor completely.

---

## 🚀 When Can You Run the Code?

### ✅ YOU CAN RUN IT NOW! (After fixing IDE)

The code will work even if the IDE shows errors. The errors are just the IDE not finding the packages - but Python will find them when you run the code correctly.

---

## 📝 How to Run the Code

### Option 1: Terminal (Recommended for First Run)

1. **Open Terminal** in VS Code/Cursor (`` Ctrl+` `` or `View > Terminal`)

2. **Navigate to project folder** (if not already there):
```bash
cd /Users/martadellagatta/Desktop/ai_video_generator
```

3. **Activate virtual environment**:
```bash
source myenv/bin/activate
```

You should see `(myenv)` at the start of your terminal prompt.

4. **Run the code**:
```bash
python main.py
```

### Option 2: VS Code/Cursor Run Button

1. **Make sure virtual environment is selected** (Step 2 above)
2. **Click the "Run" button** in the top right, OR
3. **Press**: `F5` to run with debugger

---

## 🎯 What You Need Before Running

### Required:
- ✅ Virtual environment created (`myenv`) - **DONE**
- ✅ Dependencies installed - **DONE**
- ✅ Virtual environment activated - **YOU DO THIS**

### Optional (but recommended):
- 🔑 OpenAI API key (for LLM prompt enhancement)
  - Get one at: https://platform.openai.com/api-keys
  - Set it: `export OPENAI_API_KEY="your-key-here"`
  - Or the code will work without it (just uses basic prompts)

---

## 🧪 Test if Everything Works

Run this test command in your terminal (with venv activated):

```bash
python -c "import openai, torch, diffusers, cv2; print('✅ All imports work!')"
```

If you see "✅ All imports work!" - you're ready to go!

---

## 🎬 Running Your First Video Generation

### Quick Test (No API Key Needed):

```python
from main import AIVideoGenerator

generator = AIVideoGenerator()
video_path = generator.generate_video(
    description="a white cat that reads a book in a living room on a sofa",
    optimize_for_tiktok=False  # Skip TikTok optimization for faster test
)
```

### Full Example (With TikTok Optimization):

```python
from main import AIVideoGenerator

# Set your OpenAI API key (optional)
import os
os.environ["OPENAI_API_KEY"] = "your-key-here"

generator = AIVideoGenerator()
video_path = generator.generate_video(
    description="a white cat that reads a book in a living room on a sofa",
    method="local",
    optimize_for_tiktok=True,
    tiktok_aspect="vertical"
)
```

---

## ⚠️ Important Notes

### About the Errors:
- The 5 errors you see are **IDE warnings only**
- They don't prevent the code from running
- They appear because the IDE hasn't detected the virtual environment yet
- **After Step 1-2 above, they will disappear**

### About Running:
- **First run will be slow** - the AI model downloads (~7GB)
- **CPU is slow** - GPU is 10-100x faster (if you have one)
- **Video generation takes time** - 5-15 minutes on CPU, 1-3 minutes on GPU

### About Dependencies:
- All packages ARE installed in `myenv`
- You MUST activate the virtual environment before running
- The command `source myenv/bin/activate` is essential

---

## 🔍 Troubleshooting

### "ModuleNotFoundError: No module named 'openai'"
**Solution**: You're not in the virtual environment!
```bash
source myenv/bin/activate  # Do this first!
python main.py
```

### "Command not found: python"
**Solution**: Try `python3` instead:
```bash
source myenv/bin/activate
python3 main.py
```

### IDE Still Shows Errors After Reload
**Solution**: 
1. Close VS Code/Cursor completely
2. Reopen the project
3. Select the interpreter again (Step 2)

### "CUDA out of memory" or GPU errors
**Solution**: The code will automatically use CPU if GPU fails. It's slower but works.

---

## ✅ Checklist Before Running

- [ ] Virtual environment `myenv` exists
- [ ] Dependencies installed (they are!)
- [ ] Terminal shows `(myenv)` when activated
- [ ] Test import works: `python -c "import openai; print('OK')"`
- [ ] (Optional) OpenAI API key set
- [ ] Ready to wait 5-15 minutes for first video generation

---

## 🎉 You're Ready!

Once you:
1. Activate the virtual environment (`source myenv/bin/activate`)
2. Run `python main.py`

The code will work! The IDE errors are just cosmetic - they don't affect execution.

**First run will:**
- Download the AI model (~7GB, one-time)
- Take 5-15 minutes to generate video (CPU)
- Save video to `outputs/` folder

Good luck! 🚀


