#!/usr/bin/env python3
"""
Generate all 10 PlayerTradeHub prompts as videos
Batch video generator for quick production of entire library
"""

import sys
import time
from playertradehub_auto_poster import (
    PlayerTradeHubSystem,
    logger,
    PLAYERTRADEHUB_PROMPTS
)

def main():
    """Generate all 10 videos"""

    print("\n" + "="*70)
    print("PlayerTradeHub - Batch Video Generator")
    print("Generating all 10 prompts...")
    print("="*70)

    system = PlayerTradeHubSystem()

    # Prompt IDs to generate (1-10)
    prompt_ids = list(range(1, 11))

    print(f"\nGenerating {len(prompt_ids)} videos:")
    print("-" * 70)

    for i, prompt_id in enumerate(prompt_ids, 1):
        prompt_data = PLAYERTRADEHUB_PROMPTS[prompt_id - 1]
        print(f"\n[{i}/10] Generating: {prompt_data['title']}")
        print(f"     Platforms: {', '.join(prompt_data['platforms'])}")
        print(f"     Expected views: {prompt_data['expected_views']}")

        video_path = system.generate_single_video(prompt_id)

        if video_path:
            print(f"     ✓ Success: {video_path}")
        else:
            print(f"     ✗ Failed - Check logs for details")

        # Prevent API rate limiting
        if i < len(prompt_ids):
            print("     Waiting 2 seconds...")
            time.sleep(2)

    print("\n" + "="*70)
    print("Batch generation complete!")
    print(f"Check output_videos/ directory for all generated videos")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
