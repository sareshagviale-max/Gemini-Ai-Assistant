import os
import json
import time
import tempfile
from typing import List
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from moviepy.editor import VideoFileClip, concatenate_videoclips

# API की यहाँ डालें
os.environ["GEMINI_API_KEY"] = "YOUR_API_KEY_HERE"

class CutSegment(BaseModel):
    start_sec: float
    end_sec: float
    reason: str

class EditPlan(BaseModel):
    cuts: List[CutSegment]


def merge_intervals(intervals: List[tuple[float, float]]) -> List[tuple[float, float]]:
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def compute_keep_segments(
    total_duration: float,
    cuts: List[CutSegment],
    padding_sec: float = 0.08,
    min_keep_sec: float = 0.25,
) -> List[tuple[float, float]]:
    padded_cuts = []
    for cut in cuts:
        s = max(0.0, cut.start_sec + padding_sec)
        e = min(total_duration, cut.end_sec - padding_sec)
        if e > s:
            padded_cuts.append((s, e))
    merged_cuts = merge_intervals(padded_cuts)
    keep_segments = []
    cursor = 0.0
    for cut_start, cut_end in merged_cuts:
        if cut_start - cursor >= min_keep_sec:
            keep_segments.append((cursor, cut_start))
        cursor = max(cursor, cut_end)
    if total_duration - cursor >= min_keep_sec:
        keep_segments.append((cursor, total_duration))
    return keep_segments


def analyze_video_with_gemini(
    audio_path: str, min_pause_sec: float = 0.7
) -> EditPlan:
    client = genai.Client()
    print("Uploading audio to Gemini...")
    uploaded_file = client.files.upload(file=audio_path)
    while uploaded_file.state.name == "PROCESSING":
        time.sleep(2)
        uploaded_file = client.files.get(name=uploaded_file.name)
    if uploaded_file.state.name == "FAILED":
        raise RuntimeError(f"Gemini file processing failed: {uploaded_file.name}")

    prompt = (
        "Analyze this video's audio track carefully. "
        "Identify all awkward pauses/silences longer than "
        f"{min_pause_sec} seconds, filler words (such as 'um', 'uh', 'er', "
        "'like', 'you know'), and false starts or repeated stumbles. "
        "Return accurate start_sec and end_sec timestamps in seconds for every "
        "segment that should be cut to make the video tight and engaging. "
        "Do not cut meaningful speech."
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[uploaded_file, prompt],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=EditPlan,
                temperature=0.1,
            ),
        )
        return EditPlan.model_validate_json(response.text)
    finally:
        client.files.delete(name=uploaded_file.name)


def auto_cut_video(
    input_path: str,
    output_path: str,
    min_pause_sec: float = 0.7,
    padding_sec: float = 0.08,
) -> None:
    clip = VideoFileClip(input_path)
    if clip.audio is None:
        clip.close()
        raise ValueError("Input video has no audio track.")

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp_audio:
        audio_path = tmp_audio.name
    try:
        print(f"Extracting audio from {input_path}...")
        clip.audio.write_audiofile(audio_path, logger=None)
        edit_plan = analyze_video_with_gemini(audio_path, min_pause_sec=min_pause_sec)
        print(f"Gemini identified {len(edit_plan.cuts)} segments to cut.")

        keep_segments = compute_keep_segments(
            total_duration=clip.duration,
            cuts=edit_plan.cuts,
            padding_sec=padding_sec,
        )
        if not keep_segments:
            print("No keep segments remaining; skipping export.")
            return

        print(f"Building edited video from {len(keep_segments)} kept segments...")
        subclips = [
            clip.subclipped(start, end)
            for start, end in keep_segments
        ]
        final_clip = concatenate_videoclips(subclips, method="compose")
        final_clip.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            fps=clip.fps,
        )
        final_clip.close()
        print(f"Exported auto-cut video to {output_path}")
    finally:
        clip.close()
        if os.path.exists(audio_path):
            os.remove(audio_path)


if __name__ == "__main__":
    auto_cut_video(
        input_path="raw_video.mp4",
        output_path="edited_video.mp4",
        min_pause_sec=0.7,
        padding_sec=0.08,
    )
