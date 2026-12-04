import streamlit as st
import asyncio
import tempfile
import os

from shazamio import Shazam
from streamlit_mic_recorder import mic_recorder


st.set_page_config(
    page_title="Song Recognition",
    page_icon="🎵",
    layout="centered"
)

st.title("🎵 Song Recognition")
st.write("Record a short audio clip to identify a song.")

audio = mic_recorder(
    start_prompt="🎙️ Start Recording",
    stop_prompt="⏹️ Stop Recording",
    just_once=True,
    use_container_width=True,
    format="wav"
)


async def recognize_song(filename):
    shazam = Shazam()
    result = await shazam.recognize(filename)
    return result


def identify_song(audio_bytes):

    with tempfile.NamedTemporaryFile(
        suffix=".wav",
        delete=False
    ) as temp_file:

        temp_file.write(audio_bytes)
        filename = temp_file.name

    try:
        result = asyncio.run(recognize_song(filename))

        if "track" in result:
            track = result["track"]

            return {
                "title": track.get("title", "Unknown"),
                "artist": track.get("subtitle", "Unknown"),
                "url": track.get("url", "")
            }

        return None

    finally:
        if os.path.exists(filename):
            os.remove(filename)


if audio and audio.get("bytes"):

    # st.audio(audio["bytes"], format="audio/wav")

    with st.spinner("Identifying song..."):

        try:
            song = identify_song(audio["bytes"])

            if song:
                st.success("Song identified!")

                st.subheader(song["title"])
                st.write(f"**Artist:** {song['artist']}")

                if song["url"]:
                    st.link_button(
                        "Open in Shazam",
                        song["url"]
                    )

            else:
                st.warning("No matching song found.")

        except Exception as e:
            st.error(f"Recognition error: {e}")
