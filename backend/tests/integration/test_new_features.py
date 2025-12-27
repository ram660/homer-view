"""
Test script for new features:
1. YouTube video model
2. Product links for materials
3. Execution logging
"""

from models.youtube_video import YouTubeVideo
from agents.diy_thinking_agent import diy_thinking_agent
from services.execution_logger import get_execution_logger, close_execution_logger

print("=" * 80)
print("🧪 Testing New Features")
print("=" * 80)

# Test 1: YouTube video model
print("\n1️⃣ Testing YouTube Video Model...")
test_video_data = {
    'video_id': 'test123',
    'snippet': {
        'title': 'How to Install Kitchen Cabinets',
        'description': 'A comprehensive guide to installing kitchen cabinets',
        'channelTitle': 'Home RenoVision DIY',
        'channelId': 'UC123',
        'publishedAt': '2024-01-15T10:00:00Z',
        'thumbnails': {
            'high': {'url': 'https://i.ytimg.com/vi/test123/hqdefault.jpg'},
            'medium': {'url': 'https://i.ytimg.com/vi/test123/mqdefault.jpg'},
            'default': {'url': 'https://i.ytimg.com/vi/test123/default.jpg'}
        }
    },
    'duration': '12:45',
    'view_count': 245000,
    'like_count': 8900,
    'is_trusted_channel': True
}

video = YouTubeVideo.from_youtube_api(test_video_data)
print(f"   ✅ YouTube video model works!")
print(f"   📺 Title: {video.title}")
print(f"   👤 Channel: {video.channel_name}")
print(f"   🖼️  Thumbnail: {video.thumbnail_url[:50]}...")
print(f"   ✓ Trusted: {video.is_trusted_channel}")
print(f"   ⏱️  Duration: {video.duration}")
print(f"   👁️  Views: {video.view_count:,}")

# Test reference dict conversion
ref_dict = video.to_reference_dict()
print(f"   📄 Reference dict keys: {list(ref_dict.keys())}")

# Test 2: Product links
print("\n2️⃣ Testing Product Links...")
materials = [
    {'item': 'Paint (White)', 'quantity': '2 gallons', 'purpose': 'Walls'},
    {'item': '2x4 Lumber', 'quantity': '10 pieces', 'purpose': 'Framing'},
    {'item': 'Drywall Screws', 'quantity': '1 box', 'purpose': 'Assembly'}
]

enhanced = diy_thinking_agent._add_product_links_to_materials(materials)
print(f"   ✅ Product links work!")
print(f"   📦 Materials enhanced: {len(enhanced)}")

for i, material in enumerate(enhanced, 1):
    print(f"\n   Material {i}: {material['item']}")
    print(f"   Suppliers: {len(material['supplier_links'])}")
    for link in material['supplier_links']:
        print(f"     - {link['name']}: {link['url'][:60]}...")

# Test 3: Execution logging
print("\n3️⃣ Testing Execution Logging...")
test_session_id = "test_features_session"
logger = get_execution_logger(test_session_id)

logger.log_step("test_start", {"message": "Testing execution logger"})
logger.log_prompt(
    prompt_name="test_prompt",
    prompt_text="This is a test prompt for the execution logger",
    model="gemini-2.5-flash",
    temperature=0.2
)
logger.log_llm_response(
    prompt_name="test_prompt",
    response_text="This is a test response from the LLM",
    model="gemini-2.5-flash",
    tokens_used=150
)
logger.log_image_generation(
    image_type="test_image",
    prompt="Generate a test image",
    model="gemini-2.5-flash-image",
    result_url="https://example.com/test.jpg",
    result_size_bytes=102400
)

summary = logger.get_summary()
logger.close()
close_execution_logger(test_session_id)

print(f"   ✅ Execution logging works!")
print(f"   📝 Total events: {summary['total_events']}")
print(f"   ⏱️  Total time: {summary['total_time_seconds']:.2f}s")
print(f"   📊 Event counts:")
for event_type, count in summary['event_counts'].items():
    print(f"      - {event_type}: {count}")

# Final summary
print("\n" + "=" * 80)
print("🎉 All Features Working Correctly!")
print("=" * 80)
print("\n✅ YouTube Video Model: Ready")
print("✅ Product Links: Ready")
print("✅ Execution Logging: Ready")
print("\n📁 Check execution log: execution_logs/test_features_session_*.jsonl")
print("\n🚀 Ready to test with real DIY guide generation!")
print("=" * 80)

