// The same rule as youtube_id in backend/app/schemas/recipe.py: the two YouTube
// video links we accept, each with the video's 11-character id.
const YOUTUBE_LINKS = [
  /^https:\/\/(?:www\.)?youtube\.com\/watch\?v=([A-Za-z0-9_-]{11})$/,
  /^https:\/\/youtu\.be\/([A-Za-z0-9_-]{11})$/,
]

// The video id of a YouTube video link, or null for any other address.
export function youtubeId(url) {
  for (const pattern of YOUTUBE_LINKS) {
    const match = pattern.exec(url)
    if (match) return match[1]
  }
  return null
}
