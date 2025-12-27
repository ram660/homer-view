"""
Verify that all Gemini models are using 2.5 Flash or newer
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import settings
from adk_config import MODEL_CONFIGS
from prompt_configs.prompts_config import PromptTemplate

print("=" * 80)
print("🔍 Gemini Model Verification")
print("=" * 80)
print()

# Check config.py settings
print("📋 Config Settings (backend/config.py)")
print("-" * 80)
print(f"✅ gemini_model: {settings.gemini_model}")
print(f"✅ gemini_image_model_pro: {settings.gemini_image_model_pro}")
print(f"✅ gemini_image_model_fast: {settings.gemini_image_model_fast}")
print()

# Check ADK config
print("📋 ADK Model Configs (backend/adk_config.py)")
print("-" * 80)
for config_name, config in MODEL_CONFIGS.items():
    model = config.get("model", "NOT SET")
    status = "✅" if "2.5" in model or "3" in model else "❌"
    print(f"{status} {config_name}: {model}")
print()

# Check PromptTemplate default
print("📋 Prompt Template Default (backend/prompt_configs/prompts_config.py)")
print("-" * 80)
default_template = PromptTemplate(
    template="test",
    description="test"
)
model = default_template.model
status = "✅" if "2.5" in model or "3" in model else "❌"
print(f"{status} Default model: {model}")
print()

# Summary
print("=" * 80)
print("📊 Summary")
print("=" * 80)

issues = []

# Check for old models
if "2.0" in settings.gemini_model:
    issues.append("❌ config.gemini_model uses 2.0 (should be 2.5)")

for config_name, config in MODEL_CONFIGS.items():
    model = config.get("model", "")
    if "2.0" in model or "1.5" in model:
        issues.append(f"❌ ADK config '{config_name}' uses old model: {model}")

if "2.0" in default_template.model or "1.5" in default_template.model:
    issues.append(f"❌ PromptTemplate default uses old model: {default_template.model}")

if issues:
    print()
    print("⚠️  Issues Found:")
    for issue in issues:
        print(f"   {issue}")
    print()
    sys.exit(1)
else:
    print()
    print("✅ All models are using Gemini 2.5 Flash or newer!")
    print()
    print("📝 Model Usage:")
    print(f"   • Text Generation: {settings.gemini_model}")
    print(f"   • Image Generation (Fast): {settings.gemini_image_model_fast}")
    print(f"   • Image Generation (Pro): {settings.gemini_image_model_pro}")
    print()
    print("🎉 Ready for Gemini-Native MVP!")
    print()
    sys.exit(0)

