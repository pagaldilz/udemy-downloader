# Learning Lessons

## Project Overview
This document captures key learnings, insights, and important knowledge about the Udemy Downloader project.

## Architecture Insights

### Single-Module Design
- **Decision**: Core functionality consolidated in `main.py` (~2165 lines)
- **Rationale**: Simplifies understanding of the complete flow, easier debugging
- **Trade-off**: Large file, but logical organization within (classes, functions grouped)
- **Lesson**: For CLI tools, single-file can be acceptable if well-organized

### Global State Management
- **Pattern**: Extensive use of global variables for configuration
- **Examples**: `bearer_token`, `course_url`, `quality`, `keys`, `logger`
- **Rationale**: CLI tool with single execution flow, avoids passing many parameters
- **Lesson**: Global state acceptable for CLI tools, but document clearly
- **Consideration**: Could be refactored to a config object/class for better testability

## DRM and Encryption Handling

### Widevine DRM
- **Key Extraction**: Uses PSSH (Protection System Specific Header) boxes in MP4 files
- **KID (Key ID)**: Extracted from Widevine PSSH data using protobuf parsing
- **Key Storage**: User-provided keys in `keyfile.json` (KID → Key mapping)
- **Decryption**: Happens during ffmpeg muxing via `-decryption_key` parameter
- **Lesson**: DRM keys must be obtained separately (legal/ethical considerations)

### Encryption Detection
- **Non-DRM**: `stream_urls` present in asset data
- **DRM**: `media_sources` present instead, contains DASH MPD URLs
- **Lesson**: API response structure indicates encryption status

### Video/Audio Separation
- **Pattern**: DRM videos have separate video and audio tracks
- **Process**: Download separately, extract KIDs, lookup keys, mux with decryption
- **Lesson**: DRM content requires separate handling for video and audio streams

## API Interaction Patterns

### Udemy API Structure
- **Portal-Based**: URLs include portal name (e.g., `www.udemy.com`, `udemy.com`)
- **Authentication**: Bearer token in headers + cookies for subscription courses
- **Pagination**: Many endpoints return paginated results (100 items per page)
- **Lesson**: Portal name extraction critical for correct API calls

### Cloudflare Protection
- **Visit Endpoint**: Must call `/api-2.0/visits/current/` to get Cloudflare cookies
- **TLS Fingerprinting**: Custom SSL cipher list to match mobile app fingerprint
- **Lesson**: Bypassing Cloudflare requires mimicking mobile app behavior

### Cookie Extraction
- **Browser Support**: Multiple browsers via `browser_cookie3` library
- **Use Cases**: 
  - Alternative to bearer token
  - Required for subscription courses
  - Can extract from browser automatically
- **Lesson**: Browser cookie extraction provides user-friendly authentication

## Media Format Handling

### HLS (HTTP Live Streaming)
- **Format**: M3U8 playlists with multiple quality variants
- **Processing**: Download playlist, extract variants, download segments
- **Tool**: `yt-dlp` handles HLS download with aria2c backend
- **Lesson**: HLS streams often contain 1080p for non-DRM content

### DASH (Dynamic Adaptive Streaming)
- **Format**: MPD (Media Presentation Description) XML files
- **Processing**: Parse MPD, extract format IDs, download with yt-dlp
- **Tool**: `yt-dlp` extracts formats from MPD, selects best video/audio
- **Lesson**: DASH used for DRM content, requires format ID selection

### Direct MP4 Downloads
- **Format**: Direct MP4 file URLs
- **Processing**: Simple download via aria2c
- **Lesson**: Simplest case, no special handling needed

## Download Strategy

### Concurrent Downloads
- **Configurable**: `--concurrent-downloads` (1-30, default 10)
- **Usage**: HLS/DASH segment downloads
- **Tool**: yt-dlp with aria2c backend
- **Lesson**: Higher concurrency speeds up downloads but may hit rate limits

### Resume Capability
- **Implementation**: Check file existence before download
- **Pattern**: Skip if file already exists
- **Lesson**: Simple resume via existence check, no partial download resume

### Quality Selection
- **Default**: Best available quality
- **Override**: `--quality` flag selects closest match
- **Logic**: Finds quality with minimum difference from requested
- **Lesson**: Quality selection requires parsing all available sources

## File Organization Patterns

### Output Structure
```
out_dir/
  Course Name/
    Chapter Title/
      Lecture Files
      Caption Files
      Asset Files
```
- **Naming**: Sanitized filenames with `pathvalidate`
- **Numbering**: Lecture numbering (per-chapter or continuous)
- **Lesson**: Hierarchical structure matches course organization

### Template System
- **Purpose**: Generate HTML for quizzes and articles
- **Pattern**: Template files with placeholder replacement
- **Data**: JSON embedded in HTML templates
- **Lesson**: Template-based approach allows easy customization

## Error Handling Patterns

### Retry Logic
- **Network Requests**: Up to 10 retries in `_get()` method
- **Subprocess**: Check return codes, log errors
- **Downloads**: Retry on failure (e.g., captions with 3 retries)
- **Lesson**: Retry logic critical for network operations

### Graceful Degradation
- **Missing Keys**: Log error, skip encrypted lecture
- **Missing Tools**: Check availability, exit with clear message
- **Missing Files**: Skip if already downloaded
- **Lesson**: Fail gracefully with informative messages

### Logging Strategy
- **Dual Output**: Console (colored) + File (plain text)
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Context**: Include function name and line number
- **Lesson**: Comprehensive logging essential for debugging

## Performance Considerations

### Caching
- **Course Data**: Can save/load from JSON files
- **Purpose**: Avoid re-fetching course structure
- **Limitation**: Asset URLs expire, so cache has limited lifetime
- **Lesson**: Caching useful for large courses, but URLs expire

### Pagination
- **Automatic**: `_handle_pagination()` fetches all pages
- **Efficiency**: Fetches 100 items per page, calculates total pages
- **Lesson**: Automatic pagination improves user experience

### Parallel Processing
- **Downloads**: Concurrent segment downloads
- **Lectures**: Sequential processing (one at a time)
- **Lesson**: Parallel downloads help, but sequential lecture processing is simpler

## Security and Legal Considerations

### Authentication
- **Bearer Tokens**: User-provided, not generated by tool
- **Cookies**: Extracted from user's browser
- **Lesson**: Tool doesn't handle authentication, user must provide credentials

### DRM Keys
- **User Responsibility**: User must obtain keys separately
- **Legal Warning**: Clearly stated in README
- **Lesson**: Tool provides mechanism but not keys (legal/ethical boundary)

### Terms of Service
- **Violation**: Downloading courses violates Udemy ToS
- **Disclaimer**: Clearly stated in README
- **Lesson**: Important to document legal/ethical considerations

## Code Quality Insights

### Code Reuse
- **Helper Functions**: Common operations extracted (e.g., `download_aria`, `process_caption`)
- **Extraction Methods**: Reusable methods in `Udemy` class
- **Lesson**: Good separation of concerns despite single-file structure

### Type Hints
- **Limited Usage**: Type hints used sparingly
- **Pattern**: Mostly for function parameters, not return types
- **Lesson**: Type hints helpful but not consistently applied

### Documentation
- **Comments**: Inline comments for complex logic
- **Docstrings**: Minimal, mostly for utility functions
- **README**: Comprehensive usage documentation
- **Lesson**: Good external docs, but code could use more inline docs

## Testing and Debugging

### Tool Availability Checks
- **Pattern**: Check for required tools at startup
- **Methods**: `check_for_aria()`, `check_for_ffmpeg()`, `check_for_shaka()`
- **Lesson**: Early validation prevents cryptic errors later

### Debugging Aids
- **Log Levels**: DEBUG level provides detailed information
- **Subprocess Logging**: Logs output from external tools
- **Lesson**: Comprehensive logging essential for troubleshooting

### Error Messages
- **Descriptive**: Error messages include context
- **Actionable**: Messages suggest solutions (e.g., "add keys to keyfile")
- **Lesson**: Good error messages reduce support burden

## Platform Compatibility

### Windows Primary
- **Development**: Windows is primary platform
- **Commands**: Shell commands use Windows syntax
- **Paths**: Windows path handling

### Linux Support
- **Compatibility**: Uses `os.path.join()` for cross-platform paths
- **Commands**: Conditional logic for Linux (e.g., `nice` command)
- **Lesson**: Cross-platform possible with careful path/command handling

## Future Improvement Opportunities

### Code Organization
- **Refactoring**: Could split `main.py` into multiple modules
- **Classes**: Could extract more functionality into classes
- **Config Object**: Replace globals with config object

### Error Handling
- **Partial Downloads**: Could implement resume for partial files
- **Better Retries**: Exponential backoff for retries
- **Validation**: More input validation

### Features
- **Progress Tracking**: Better progress indication for large courses
- **Resume**: Resume interrupted downloads
- **Batch Processing**: Download multiple courses

### Testing
- **Unit Tests**: Add unit tests for key functions
- **Integration Tests**: Test with mock Udemy API
- **CI/CD**: Automated testing pipeline

## Key Takeaways

1. **Single-file can work**: For CLI tools, single-file structure can be acceptable if well-organized
2. **Global state acceptable**: For CLI tools with single execution flow, globals are reasonable
3. **External tools**: Leveraging existing tools (ffmpeg, yt-dlp) avoids reinventing the wheel
4. **Comprehensive logging**: Essential for debugging complex operations
5. **Graceful degradation**: Handle errors gracefully with informative messages
6. **User responsibility**: Tool provides mechanism, user provides credentials/keys
7. **Legal considerations**: Important to document legal/ethical boundaries
8. **Template system**: Simple but effective for generating structured output
9. **Pagination handling**: Automatic pagination improves UX
10. **DRM complexity**: DRM handling requires understanding of encryption, key extraction, and decryption

