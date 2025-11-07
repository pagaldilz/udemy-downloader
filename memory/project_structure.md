# Project Structure

## Overview
The Udemy Downloader is a Python-based utility for downloading Udemy courses, with support for DRM-protected content. The project is organized into a single-module structure with supporting utility files.

## Directory Structure

```
udemy-downloader-master/
├── main.py                          # Main entry point and core logic
├── constants.py                     # Constants, URLs, and configuration
├── utils.py                         # Utility functions (KID extraction)
├── tls.py                           # Custom SSL/TLS adapter
├── vtt_to_srt.py                    # Subtitle conversion utility
├── mp4parse.py                      # MP4 file parsing library
├── widevine_pssh_data_pb2.py        # Generated protobuf code
├── widevine_pssh_data.proto         # Protobuf definition
├── requirements.txt                 # Python dependencies
├── Dockerfile                       # Docker container definition
├── docker-compose.yml               # Docker Compose configuration
├── keyfile.example.json             # Example keyfile template
├── LICENSE                          # MIT License
├── README.md                        # Project documentation
├── templates/                      # HTML templates for quizzes/articles
│   ├── article_template.html
│   ├── coding_assignment_template.html
│   └── quiz_template.html
├── logs/                            # Generated log files (created at runtime)
├── saved/                           # Cached course data (created at runtime)
├── temp/                            # Temporary M3U8/MPD files (created at runtime)
└── out_dir/                         # Download output directory (created at runtime)
```

## Core Modules

### main.py
**Purpose**: Main entry point containing all core functionality

**Key Components**:
- **Global Variables**: Configuration and state management
- **pre_run()**: Argument parsing, logger setup, directory creation
- **Udemy Class**: Main API interaction class
  - Course information extraction
  - Curriculum parsing
  - Lecture/asset extraction
  - Media source extraction (HLS, DASH, M3U8, MPD)
- **Session Class**: HTTP session management with retry logic
- **UdemyAuth Class**: Authentication handling (minimal implementation)
- **Download Functions**: `download()`, `download_aria()`, `handle_segments()`
- **Processing Functions**: `process_lecture()`, `process_caption()`, `process_quiz()`
- **Main Function**: Orchestrates the download process

**Key Functions**:
- `parse_chapter_filter()`: Parses chapter filter strings (e.g., "1,3-5,7")
- `mux_process()`: Muxes video and audio with optional H.265 encoding
- `check_for_aria()`, `check_for_ffmpeg()`, `check_for_shaka()`: Tool availability checks
- `parse_new()`: Main course parsing and download orchestration
- `_print_course_info()`: Course information display

### constants.py
**Purpose**: Centralized constants and configuration

**Key Components**:
- **CLIENT_SECRET**, **CLIENT_ID**: Udemy API credentials
- **BASIC_AUTH**: Base64-encoded authentication
- **HEADERS**: Default HTTP headers for Udemy API
- **URLS Class**: All API endpoint templates
  - `CURRICULUM_ITEMS`: Course curriculum endpoint
  - `COURSE`: Course information endpoint
  - `QUIZ`: Quiz data endpoint
  - `VISIT`: Cloudflare visit endpoint
  - And more...
- **CURRICULUM_ITEMS_PARAMS**: Query parameters for curriculum requests
- **Path Constants**: `HOME_DIR`, `SAVED_DIR`, `KEY_FILE_PATH`, `LOG_DIR_PATH`, etc.
- **Logging Constants**: `LOG_FORMAT`, `LOG_DATE_FORMAT`, `LOG_LEVEL`

### utils.py
**Purpose**: Utility functions for DRM key extraction

**Key Functions**:
- `extract_kid(mp4_file)`: Extracts Key ID (KID) from MP4 file's PSSH box
  - Uses `mp4parse` to parse MP4 structure
  - Extracts Widevine PSSH data
  - Returns hex-encoded content ID (KID)

### tls.py
**Purpose**: Custom SSL/TLS configuration

**Key Components**:
- **SSLCiphers Class**: Custom HTTPAdapter for TLS cipher configuration
  - Allows custom cipher list to change TLS fingerprint
  - Used to bypass certain security checks

### vtt_to_srt.py
**Purpose**: Subtitle format conversion

**Key Functions**:
- `convert(directory, filename)`: Converts WebVTT (.vtt) to SubRip (.srt) format
  - Reads VTT file using `webvtt` library
  - Converts to SRT format using `pysrt`
  - Handles HTML entity unescaping

### mp4parse.py
**Purpose**: MP4 file format parser

**Key Components**:
- Parses MP4 box structure (moov, moof, pssh, etc.)
- Used by `utils.py` to extract PSSH data for DRM key identification
- Based on F4V/MP4 specification

### widevine_pssh_data_pb2.py
**Purpose**: Generated Protocol Buffer code for Widevine PSSH data

**Source**: Generated from `widevine_pssh_data.proto`
**Usage**: Parses Widevine PSSH payload to extract content ID (KID)

## Data Flow

### Course Download Flow
1. **Initialization** (`pre_run()`)
   - Parse command-line arguments
   - Setup logging
   - Create directories
   - Load decryption keys from `keyfile.json`

2. **Authentication** (`main()`)
   - Extract bearer token from args or `.env`
   - Initialize `Udemy` session
   - Visit portal to get Cloudflare cookies
   - Set authentication headers

3. **Course Information** (`_extract_course_info()`)
   - Extract portal name and course name from URL
   - Fetch user's subscribed courses
   - Match course by name/ID
   - Return course ID and info

4. **Curriculum Extraction** (`_extract_course_curriculum()`)
   - Fetch paginated curriculum items
   - Parse chapters, lectures, quizzes
   - Build course structure

5. **Lecture Processing** (`parse_new()`)
   - Iterate through chapters (with optional filtering)
   - For each lecture:
     - Parse lecture data (`_parse_lecture()`)
     - Extract media sources (HLS/DASH/MP4)
     - Extract subtitles
     - Extract supplementary assets
     - Download video (if not encrypted or with DRM keys)
     - Download captions (if requested)
     - Download assets (if requested)

6. **Video Download** (`process_lecture()`)
   - **Non-DRM**: Direct download via aria2c or yt-dlp
   - **DRM**: 
     - Download encrypted segments via yt-dlp
     - Extract KID from video/audio files
     - Lookup decryption keys
     - Mux with ffmpeg (decryption happens during muxing)

## File Types and Formats

### Input Files
- **keyfile.json**: JSON mapping of KID to decryption key
  ```json
  {
    "kid_hex_string": "decryption_key_hex_string"
  }
  ```
- **.env**: Optional environment variables
  - `UDEMY_BEARER`: Bearer token
- **cookies.txt**: Netscape format cookies (optional)

### Output Files
- **Video**: MP4 files (H.264 or H.265 encoded)
- **Subtitles**: SRT files (converted from VTT)
- **Articles**: HTML files with template
- **Quizzes**: HTML files with embedded JSON data
- **Assets**: Various file types (PDF, audio, source code, etc.)

### Temporary Files
- **M3U8/MPD**: Stored in `temp/` directory during processing
- **Encrypted Segments**: Temporary `.encrypted.mp4` and `.encrypted.m4a` files

### Cache Files
- **course_content.json**: Raw curriculum data
- **_udemy.json**: Parsed course structure

## External Dependencies

### System Tools (Required in PATH)
- **ffmpeg**: Video processing, muxing, encoding
- **aria2c**: Download manager
- **shaka-packager**: DRM handling (checked but not actively used)
- **yt-dlp**: Video downloader for HLS/DASH streams

### Python Packages
See `requirements.txt` for complete list. Key packages:
- `requests`: HTTP client
- `yt-dlp`: Video downloading
- `m3u8`: M3U8 playlist parsing
- `browser_cookie3`: Browser cookie extraction
- `protobuf`: Protocol buffer support
- `beautifulsoup4`: HTML parsing
- And more...

## Configuration

### Command-Line Arguments
See `README.md` for full list. Key options:
- `-c, --course-url`: Course URL (required)
- `-b, --bearer`: Bearer token
- `-q, --quality`: Video quality
- `--download-captions`: Download subtitles
- `--download-assets`: Download lecture assets
- `--use-h265`: Encode with H.265
- `--chapter`: Filter specific chapters
- And many more...

### Runtime Configuration
- **Output Directory**: `out_dir/` (default) or `--out` option
- **Logging**: `logs/` directory with timestamped files
- **Cache**: `saved/` directory for course data
- **Temporary Files**: `temp/` directory for M3U8/MPD files

## Key Design Decisions

### Single-File Main Module
- Most functionality in `main.py` for simplicity
- Utility functions separated into focused modules
- Easy to understand flow in one file

### Global State Management
- Extensive use of global variables for configuration
- Allows easy access across functions
- Initialized in `pre_run()` function

### Template-Based HTML Generation
- HTML templates for quizzes and articles
- JSON data embedded in templates
- Consistent output format

### Subprocess-Based Tool Execution
- External tools (ffmpeg, yt-dlp, aria2c) executed via subprocess
- Allows leveraging existing tools without reimplementation
- Cross-platform compatibility

### Pagination Handling
- `_handle_pagination()` method for API pagination
- Automatically fetches all pages
- Handles connection errors with retries

## Extension Points

### Adding New Asset Types
- Extend `_extract_supplementary_assets()` or add new extraction methods
- Add processing logic in `parse_new()` function
- Update asset type handling in download loop

### Adding New Media Formats
- Extend `_extract_sources()` or `_extract_media_sources()`
- Add download handler in `process_lecture()`
- Update quality selection logic

### Custom Authentication
- Extend `UdemyAuth` class
- Modify `Session` class for custom headers/cookies
- Update authentication flow in `main()`

