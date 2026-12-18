#!/bin/zsh

# Function to compress a video
compress_video() {
  local input_file=$1
  local output_file="${input_file%.*}.h265.mp4"

  echo "\n\n\nCompressing $input_file to $output_file..."

  time ffmpeg -i "$input_file" -filter:v fps=30 -c:v libx265 -vtag hvc1 -c:a copy "$output_file"
  local dir="${input_file:h}"
  local base="${input_file:t}"
  mkdir -p "$dir/uncompressed"
  mv "$input_file" "$dir/uncompressed/dup-$base"
}

# Check if the user provided at least one file
if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <file1> <file2> ... <fileN>"
  exit 1
fi

# Iterate over all provided files
for video_file in "$@"; do
  if [[ -f "$video_file" ]]; then
    compress_video "$video_file"
  else
    echo "File $video_file does not exist."
  fi
done

echo "Compression completed."
