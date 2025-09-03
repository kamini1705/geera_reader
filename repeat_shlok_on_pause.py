import os
import numpy as np
import pandas as pd
import soundfile as sf

def repeat_shlok_on_pauses(audio_folder, pause_timings_csv, output_folder):
    # Load pause timings CSV
    pauses = pd.read_csv(pause_timings_csv)
    files = pauses['file'].unique()

    # Create output folder if it does not exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Process each file separately
    for fname in files:
        input_path = os.path.join(audio_folder, fname)
        if not os.path.exists(input_path):
            print(f"File not found: {input_path}")
            continue

        # Read audio file
        y, sr = sf.read(input_path, always_2d=False)
        file_pauses = pauses[pauses['file'] == fname].sort_values('start_sec')

        segments = []
        last_end = 0.0

        for _, row in file_pauses.iterrows():
            pause_start = row['start_sec']
            pause_end = row['end_sec']

            # Segment from last end to pause start
            seg_start_smpl = int(round(last_end * sr))
            seg_end_smpl = int(round(pause_start * sr))
            segment = y[seg_start_smpl:seg_end_smpl]

            # Append the segment twice to repeat
            segments.append(segment)
            segments.append(segment)

            last_end = pause_end

        # Add final segment after last pause, repeated twice
        seg_start_smpl = int(round(last_end * sr))
        final_segment = y[seg_start_smpl:]
        if final_segment.size > 0:
            segments.append(final_segment)
            segments.append(final_segment)

        # Concatenate all repeated segments
        y_out = np.concatenate(segments)
        out_path = os.path.join(output_folder, fname.replace('.wav', '_repeated.wav'))
        sf.write(out_path, y_out, sr)
        print("Wrote:", out_path)

if __name__ == "__main__":
    # Change these paths as per your local setup
    audio_folder = "gita_audio_paused"          # Folder with your WAV files inside your VS Code workspace folder
    pause_timings_csv = "gita_pause_timings.csv" # Your pause timings CSV file in the same folder as script
    output_folder = "output_repeated"            # Output folder to save repeated audio files

    repeat_shlok_on_pauses(audio_folder, pause_timings_csv, output_folder)
