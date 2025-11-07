# -*- coding: utf-8 -*-
"""
Streamlit GUI for Udemy Downloader
"""
import json
import os
import subprocess
import threading
import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Suppress Streamlit warnings about rerun
import warnings
warnings.filterwarnings("ignore", category=UserWarning)

from constants import KEY_FILE_PATH
from main import (
    check_for_aria,
    check_for_ffmpeg,
    check_for_shaka,
    parse_chapter_filter,
    run_download,
)
from streamlit_handler import StreamlitLogHandler

# Page configuration
st.set_page_config(
    page_title="Udemy Downloader",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'download_status' not in st.session_state:
    st.session_state.download_status = 'ready'  # ready, fetching, downloading, complete, error
if 'course_info' not in st.session_state:
    st.session_state.course_info = None
if 'download_progress' not in st.session_state:
    st.session_state.download_progress = 0.0
if 'download_thread' not in st.session_state:
    st.session_state.download_thread = None
if 'download_result' not in st.session_state:
    st.session_state.download_result = None


def check_tools():
    """Check availability of required tools."""
    return {
        'aria2c': check_for_aria(),
        'ffmpeg': check_for_ffmpeg(),
        'shaka': check_for_shaka()
    }


def format_log_entry(entry):
    """Format a log entry for display with color coding."""
    level = entry.get('level', 'INFO')
    message = entry.get('message', '')
    
    # Color coding based on log level
    if level == 'ERROR' or level == 'CRITICAL':
        return f"🔴 **{level}**: {message}"
    elif level == 'WARNING':
        return f"🟡 **{level}**: {message}"
    elif level == 'INFO':
        return f"ℹ️ **{level}**: {message}"
    elif level == 'DEBUG':
        return f"🔵 **{level}**: {message}"
    else:
        return f"**{level}**: {message}"


def run_download_thread(config_dict, log_handler):
    """Run download in a separate thread."""
    try:
        st.session_state.download_status = 'downloading'
        result = run_download(config_dict, log_handler)
        st.session_state.download_result = result
        if result['success']:
            st.session_state.download_status = 'complete'
        else:
            st.session_state.download_status = 'error'
    except Exception as e:
        st.session_state.download_result = {'success': False, 'message': str(e)}
        st.session_state.download_status = 'error'


def main():
    """Main Streamlit application."""
    
    # Title
    st.title("📚 Udemy Course Downloader")
    st.markdown("Download Udemy courses with an easy-to-use interface")
    
    # Sidebar - Configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Course URL
        course_url = st.text_input(
            "Course URL *",
            value=st.session_state.get('course_url', ''),
            help="The URL of the Udemy course to download"
        )
        
        # Bearer Token
        st.subheader("Authentication")
        bearer_token = st.text_input(
            "Bearer Token",
            value=st.session_state.get('bearer_token', ''),
            type="password",
            help="Your Udemy bearer token. Can also be set in .env file as UDEMY_BEARER"
        )
        
        # Browser selection
        browser = st.selectbox(
            "Browser (for cookie extraction)",
            options=[None, "chrome", "firefox", "opera", "edge", "brave", "chromium", "vivaldi", "safari"],
            index=0,
            help="Select browser to extract cookies from (alternative to bearer token)"
        )
        
        # Download Options
        st.subheader("Download Options")
        
        col1, col2 = st.columns(2)
        with col1:
            dl_assets = st.checkbox("Download Assets", value=False)
            dl_captions = st.checkbox("Download Captions", value=False)
            dl_quizzes = st.checkbox("Download Quizzes", value=False)
        
        with col2:
            skip_lectures = st.checkbox("Skip Lectures", value=False)
            keep_vtt = st.checkbox("Keep VTT Files", value=False)
            skip_hls = st.checkbox("Skip HLS Streams", value=False)
        
        # Quality Selection
        quality_options = {
            "Best Available": None,
            "2160p (4K)": 2160,
            "1440p": 1440,
            "1080p (Full HD)": 1080,
            "720p (HD)": 720,
            "480p": 480,
            "360p": 360,
            "240p": 240
        }
        quality_label = st.selectbox(
            "Video Quality",
            options=list(quality_options.keys()),
            index=0
        )
        quality = quality_options[quality_label]
        
        # Caption Language
        caption_locale = st.text_input(
            "Caption Language",
            value="en",
            help="Language code (e.g., 'en', 'es', 'fr'). Use 'all' to download all captions."
        )
        
        # Advanced Options
        with st.expander("🔧 Advanced Options"):
            concurrent_downloads = st.slider(
                "Concurrent Downloads",
                min_value=1,
                max_value=30,
                value=10,
                help="Number of parallel downloads for segments (1-30)"
            )
            
            use_h265 = st.checkbox("Use H.265 Encoding", value=False)
            
            if use_h265:
                h265_crf = st.slider(
                    "H.265 CRF",
                    min_value=0,
                    max_value=51,
                    value=28,
                    help="Constant Rate Factor (lower = better quality, larger file)"
                )
                
                h265_preset = st.selectbox(
                    "H.265 Preset",
                    options=["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"],
                    index=5,
                    help="Encoding speed vs compression efficiency"
                )
                
                use_nvenc = st.checkbox("Use NVIDIA NVENC (Hardware Acceleration)", value=False)
            else:
                h265_crf = 28
                h265_preset = "medium"
                use_nvenc = False
            
            chapter_filter_str = st.text_input(
                "Chapter Filter",
                value="",
                help="Comma-separated chapter numbers or ranges (e.g., '1,3-5,7,9-11')"
            )
            
            output_dir = st.text_input(
                "Output Directory",
                value=os.path.join(os.getcwd(), "out_dir"),
                help="Directory where downloaded courses will be saved"
            )
            
            use_continuous_lecture_numbers = st.checkbox(
                "Continuous Lecture Numbers",
                value=False,
                help="Don't restart numbering at 1 in each chapter"
            )
            
            id_as_course_name = st.checkbox(
                "Use Course ID as Name",
                value=False,
                help="Use course ID instead of course name for output directory (reduces path length)"
            )
            
            is_subscription_course = st.checkbox(
                "Subscription Course",
                value=False,
                help="Mark as subscription-based course"
            )
            
            log_level = st.selectbox(
                "Log Level",
                options=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
                index=1
            )
            
            save_to_file = st.checkbox("Save Course Data to File", value=False)
            load_from_file = st.checkbox("Load Course Data from File", value=False)
        
        # Keyfile Upload
        st.subheader("🔐 DRM Keys")
        uploaded_keyfile = st.file_uploader(
            "Upload keyfile.json",
            type=['json'],
            help="Upload your keyfile.json containing DRM decryption keys"
        )
        
        if uploaded_keyfile is not None:
            try:
                keyfile_content = uploaded_keyfile.read()
                keys_data = json.loads(keyfile_content)
                
                # Save to project directory
                with open(KEY_FILE_PATH, 'wb') as f:
                    f.write(keyfile_content)
                
                st.success(f"✅ Keyfile uploaded successfully! ({len(keys_data)} keys)")
            except json.JSONDecodeError:
                st.error("❌ Invalid JSON file!")
            except Exception as e:
                st.error(f"❌ Error uploading keyfile: {str(e)}")
        
        # Check if keyfile exists
        if os.path.exists(KEY_FILE_PATH):
            try:
                with open(KEY_FILE_PATH, 'r') as f:
                    keys_data = json.load(f)
                st.info(f"📄 Keyfile loaded ({len(keys_data)} keys)")
            except:
                st.warning("⚠️ Keyfile exists but could not be read")
        else:
            st.warning("⚠️ No keyfile found. DRM videos cannot be decrypted.")
        
        # Tool Availability
        st.subheader("🛠️ Tool Status")
        tools = check_tools()
        
        tool_status = {
            'aria2c': ('✅' if tools['aria2c'] else '❌', 'Aria2c'),
            'ffmpeg': ('✅' if tools['ffmpeg'] else '❌', 'FFmpeg'),
            'shaka': ('✅' if tools['shaka'] else '❌', 'Shaka Packager')
        }
        
        for tool_key, (status, name) in tool_status.items():
            st.text(f"{status} {name}")
        
        if not all(tools.values()) and not skip_lectures:
            st.warning("⚠️ Some required tools are missing!")
    
    # Main Area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Status Indicator
        status_emoji = {
            'ready': '⚪',
            'fetching': '🔄',
            'downloading': '⬇️',
            'complete': '✅',
            'error': '❌'
        }
        
        status_text = {
            'ready': 'Ready',
            'fetching': 'Fetching Course Info...',
            'downloading': 'Downloading...',
            'complete': 'Download Complete!',
            'error': 'Error Occurred'
        }
        
        status = st.session_state.download_status
        st.markdown(f"### {status_emoji.get(status, '⚪')} Status: {status_text.get(status, 'Unknown')}")
    
    with col2:
        if st.button("🔄 Clear Logs", use_container_width=True):
            if 'log_handler' in st.session_state:
                st.session_state.log_handler.clear_logs()
            st.session_state.logs = []
            st.rerun()
    
    # Action Buttons
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fetch_info = st.button("📋 Fetch Course Info", use_container_width=True, type="primary")
    
    with col2:
        start_download = st.button("⬇️ Start Download", use_container_width=True, type="primary")
    
    with col3:
        stop_download = st.button("⏹️ Stop Download", use_container_width=True, disabled=st.session_state.download_status not in ['downloading', 'fetching'])
    
    # Course Information Display
    if st.session_state.course_info:
        st.subheader("📖 Course Information")
        course_info = st.session_state.course_info
        
        info_col1, info_col2, info_col3 = st.columns(3)
        with info_col1:
            st.metric("Chapters", course_info.get('total_chapters', 0))
        with info_col2:
            st.metric("Lectures", course_info.get('total_lectures', 0))
        with info_col3:
            st.metric("Title", course_info.get('title', 'N/A')[:30] + '...' if len(course_info.get('title', '')) > 30 else course_info.get('title', 'N/A'))
        
        # Display chapters
        if course_info.get('chapters'):
            with st.expander("📑 View Chapters"):
                for chapter in course_info['chapters']:
                    st.text(f"Chapter {chapter.get('chapter_index', 'N/A')}: {chapter.get('chapter_title', 'N/A')} ({chapter.get('lecture_count', 0)} lectures)")
    
    # Progress Bar
    if st.session_state.download_status in ['downloading', 'fetching']:
        progress = st.session_state.download_progress
        st.progress(progress)
        st.caption(f"Progress: {progress * 100:.1f}%")
    
    # Process chapter filter
    chapter_filter = None
    if chapter_filter_str:
        try:
            chapter_filter = parse_chapter_filter(chapter_filter_str)
        except Exception as e:
            st.error(f"Invalid chapter filter: {str(e)}")
    
    # Build configuration dictionary
    config_dict = {
        'course_url': course_url,
        'bearer_token': bearer_token if bearer_token else None,
        'quality': quality,
        'caption_locale': caption_locale,
        'concurrent_downloads': concurrent_downloads,
        'dl_assets': dl_assets,
        'dl_captions': dl_captions,
        'dl_quizzes': dl_quizzes,
        'skip_lectures': skip_lectures,
        'keep_vtt': keep_vtt,
        'skip_hls': skip_hls,
        'use_h265': use_h265,
        'h265_crf': h265_crf if use_h265 else 28,
        'h265_preset': h265_preset if use_h265 else 'medium',
        'use_nvenc': use_nvenc if use_h265 else False,
        'browser': browser,
        'is_subscription_course': is_subscription_course,
        'id_as_course_name': id_as_course_name,
        'use_continuous_lecture_numbers': use_continuous_lecture_numbers,
        'chapter_filter': chapter_filter,
        'output_dir': output_dir,
        'log_level': log_level,
        'save_to_file': save_to_file,
        'load_from_file': load_from_file,
        'info': False
    }
    
    # Initialize log handler
    if 'log_handler' not in st.session_state:
        st.session_state.log_handler = StreamlitLogHandler()
    
    # Handle button clicks
    if fetch_info:
        if not course_url:
            st.error("❌ Please enter a course URL!")
        else:
            st.session_state.download_status = 'fetching'
            config_dict['info'] = True
            
            try:
                result = run_download(config_dict, st.session_state.log_handler)
                if result['success']:
                    st.session_state.course_info = result.get('course_info')
                    st.session_state.download_status = 'ready'
                    st.success("✅ Course information fetched successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Error: {result['message']}")
                    st.session_state.download_status = 'error'
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.session_state.download_status = 'error'
    
    if start_download:
        if not course_url:
            st.error("❌ Please enter a course URL!")
        elif not bearer_token and not browser:
            st.error("❌ Please provide either a bearer token or select a browser for cookie extraction!")
        else:
            st.session_state.download_status = 'downloading'
            config_dict['info'] = False
            
            # Run download in thread
            thread = threading.Thread(
                target=run_download_thread,
                args=(config_dict, st.session_state.log_handler)
            )
            thread.daemon = True
            thread.start()
            st.session_state.download_thread = thread
            st.rerun()
    
    if stop_download:
        st.session_state.download_status = 'ready'
        st.info("⏹️ Download stopped by user")
        st.rerun()
    
    # Display download result
    if st.session_state.download_result:
        result = st.session_state.download_result
        if result['success']:
            st.success(f"✅ {result['message']}")
        else:
            st.error(f"❌ {result['message']}")
    
    # Real-time Logs Display
    st.subheader("📝 Logs")
    
    # Get logs from handler
    logs = []
    if 'log_handler' in st.session_state:
        try:
            logs = st.session_state.log_handler.get_logs()
        except:
            pass
    
    if logs:
        # Display logs in a scrollable text area
        log_text = "\n".join([format_log_entry(log) for log in logs])
        
        # Auto-scroll to bottom
        st.text_area(
            "Download Logs",
            value=log_text,
            height=400,
            disabled=True,
            key="log_display"
        )
        
        # Export logs button
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("💾 Export Logs"):
                log_file = f"udemy_downloader_logs_{int(time.time())}.txt"
                try:
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.write(log_text)
                    st.success(f"✅ Logs exported to {log_file}")
                except Exception as e:
                    st.error(f"❌ Error exporting logs: {str(e)}")
    else:
        st.info("No logs yet. Start a download to see logs here.")
    
    # Auto-refresh when downloading
    if st.session_state.download_status in ['downloading', 'fetching']:
        # Use a placeholder with a timer to trigger auto-refresh
        placeholder = st.empty()
        with placeholder:
            st.caption("🔄 Auto-refreshing every 2 seconds...")
        
        # Schedule a rerun after a short delay
        time.sleep(2)
        st.rerun()


if __name__ == "__main__":
    main()

