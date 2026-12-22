# YouTube Data API v3 - Python Project

A complete Python toolkit for fetching YouTube channel data, video statistics, search results, and analytics using the YouTube Data API v3, with **Neon/PostgreSQL** database integration for persistent storage.

## Features

- **Channel Information**: Get channel stats, branding, playlists
- **Video Data**: Fetch video details, statistics, content details
- **Search**: Search videos and channels with filters
- **Analytics**: Access YouTube Analytics (requires OAuth)
- **Comments**: Fetch video comments
- **Export**: Save data to CSV, Excel, or JSON
- **Database Storage**: Persist data to Neon/PostgreSQL with SQLAlchemy ORM
- **Incremental Sync**: Upsert channels, videos, and daily analytics
- **Query & Analysis**: Query stored data with filtering and aggregation

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Get API Credentials

#### API Key (for public data)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable **YouTube Data API v3**
4. Create credentials → **API Key**
5. Copy the key

#### OAuth 2.0 (for Analytics & private data)
1. In Google Cloud Console, go to **APIs & Services** → **Credentials**
2. Create **OAuth 2.0 Client ID** → Application type: **Desktop app**
3. Download `client_secrets.json` and place in project root
4. Add authorized redirect URI: `http://localhost:8080/`

### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```env
YOUTUBE_API_KEY=your_api_key_here
YOUTUBE_CLIENT_ID=your_client_id_here
YOUTUBE_CLIENT_SECRET=your_client_secret_here

# Neon/PostgreSQL Database (optional but recommended)
# Get from Neon Console: https://console.neon.tech/
DATABASE_URL=postgresql://user:password@ep-xxx.region.aws.neon.tech/dbname?sslmode=require
```

## Usage

### Get Channel Statistics
```bash
python scripts/get_channel_stats.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw
```

### Get All Channel Videos
```bash
python scripts/get_channel_videos.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --max-results 500
```

### Search Videos
```bash
python scripts/search_videos.py --query "python tutorial" --max-results 50 --order viewCount
```

### Get Analytics (requires OAuth)
```bash
python scripts/get_analytics.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --start-date 2024-01-01 --end-date 2024-12-31
```

### Get Video Analytics (requires OAuth)
```bash
python scripts/get_analytics.py --video-id dQw4w9WgXcQ --start-date 2024-01-01 --end-date 2024-12-31
```

### Database Operations (Neon/PostgreSQL)

#### Initialize Database Tables
```bash
python scripts/sync_to_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --init-only
```

#### Sync Channel, Videos & Analytics to Database
```bash
# Basic sync (channel + videos)
python scripts/sync_to_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --max-videos 500

# Full sync with analytics (requires OAuth)
python scripts/sync_to_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --oauth --analytics-days 30
```

#### Query Data from Database
```bash
# List all channels in database
python scripts/query_db.py --list-channels

# Get top 10 videos by views
python scripts/query_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --top-videos 10

# Get recent 20 videos
python scripts/query_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --recent-videos 20

# Get channel analytics for last 30 days
python scripts/query_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --analytics-days 30

# Get video analytics for specific video
python scripts/query_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --video-analytics dQw4w9WgXcQ

# Export query results
python scripts/query_db.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw --top-videos 10 --export top_videos.csv --format csv
```

## Output Formats

All scripts support `--format` option:
- `csv` - Comma-separated values
- `excel` - Excel workbook (.xlsx)
- `json` - JSON format
- `all` - All three formats (default)

## Project Structure

```
Youtube Data API/
├── config.py              # Configuration & credentials
├── youtube_client.py      # Main API client class
├── database.py            # Database models & repositories (SQLAlchemy)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
├── README.md              # This file
└── scripts/
    ├── get_channel_stats.py    # Channel statistics → CSV/Excel/JSON
    ├── get_channel_videos.py   # All channel videos
    ├── search_videos.py        # Video search
    ├── get_analytics.py        # YouTube Analytics
    ├── sync_to_db.py           # Sync YouTube data to Neon/PostgreSQL
    └── query_db.py             # Query data from database
```

## Common Metrics (Analytics API)

| Metric | Description |
|--------|-------------|
| `views` | Total views |
| `estimatedMinutesWatched` | Estimated watch time |
| `averageViewDuration` | Average view duration |
| `subscribersGained` | Subscribers gained |
| `subscribersLost` | Subscribers lost |
| `likes` | Likes |
| `comments` | Comments |
| `shares` | Shares |
| `annotationClickThroughRate` | Annotation CTR |

## Common Dimensions (Analytics API)

| Dimension | Description |
|-----------|-------------|
| `day` | Daily breakdown |
| `video` | Per video |
| `country` | By country |
| `subscribedStatus` | Subscribed vs non-subscribed |
| `ageGroup` | Age groups |
| `gender` | Gender |
| `deviceType` | Device type |

## Example: Using the Client Directly

```python
from youtube_client import YouTubeClient

# Public data only (API key)
client = YouTubeClient(use_oauth=False)

# Get channel info
channel = client.get_channel_info(channel_id="UC_x5XG1OV2P6uZZ5FSM9Ttw")

# Get channel videos
videos = client.get_channel_videos("UC_x5XG1OV2P6uZZ5FSM9Ttw", max_results=100)

# Search videos
results = client.search_videos("python tutorial", max_results=20, order="viewCount")

# Export to Excel
client.export_to_excel(videos, "my_videos.xlsx")
```

## Database Models

### Channel
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `channel_id` | String(24) | YouTube Channel ID (UC...) |
| `title` | String(255) | Channel title |
| `description` | Text | Channel description |
| `subscriber_count` | BigInteger | Subscriber count |
| `view_count` | BigInteger | Total views |
| `video_count` | Integer | Total videos |
| `raw_data` | JSON | Full API response |

### Video
| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `video_id` | String(11) | YouTube Video ID |
| `channel_id` | UUID | Foreign key to Channel |
| `title` | String(255) | Video title |
| `view_count` | BigInteger | View count |
| `like_count` | BigInteger | Like count |
| `published_at` | DateTime | Publication date |
| `raw_data` | JSON | Full API response |

### ChannelAnalytics (Daily Snapshots)
| Field | Type | Description |
|-------|------|-------------|
| `channel_id` | UUID | Foreign key to Channel |
| `date` | DateTime | Analytics date |
| `views` | BigInteger | Daily views |
| `estimated_minutes_watched` | BigInteger | Watch time |
| `average_view_duration` | Float | Avg duration |
| `subscribers_gained` | Integer | Net subscribers |
| `raw_data` | JSON | Full API response |

### VideoAnalytics (Daily Snapshots)
| Field | Type | Description |
|-------|------|-------------|
| `video_id` | UUID | Foreign key to Video |
| `date` | DateTime | Analytics date |
| `views` | BigInteger | Daily views |
| `estimated_minutes_watched` | BigInteger | Watch time |
| `average_view_duration` | Float | Avg duration |
| `likes` | BigInteger | Likes |
| `comments` | Integer | Comments |
| `raw_data` | JSON | Full API response |

## Using Database in Code

```python
from database import init_db, session_scope, ChannelRepository, VideoRepository, AnalyticsRepository

# Initialize (run once at startup)
init_db()

# Sync channel data
with session_scope() as session:
    channel_repo = ChannelRepository(session)
    video_repo = VideoRepository(session)

    # Upsert channel
    channel = channel_repo.upsert_channel(channel_data)

    # Bulk upsert videos
    video_repo.bulk_upsert_videos(videos_data)

    # Query top videos
    top_videos = video_repo.get_top_videos(channel.id, limit=10)

# Query analytics
with session_scope() as session:
    analytics_repo = AnalyticsRepository(session)
    analytics = analytics_repo.get_channel_analytics(
        channel.id,
        start_date=datetime(2024, 1, 1),
        end_date=datetime(2024, 12, 31)
    )
```

## OAuth Flow

First run with OAuth will open browser for authentication:
```bash
python scripts/get_analytics.py --channel-id UC_x5XG1OV2P6uZZ5FSM9Ttw
```

A `token.json` file will be created for subsequent runs.

## Rate Limits

- **API Key**: 10,000 units/day (default)
- **OAuth**: Higher quotas available
- Each request costs different units (search: 100, videos.list: 1, etc.)

## Troubleshooting

1. **"API Key not found"** - Check `.env` file exists and has `YOUTUBE_API_KEY`
2. **"Quota exceeded"** - Wait for quota reset (midnight Pacific) or request increase
3. **"OAuth required"** - Use `--oauth` flag and ensure `client_secrets.json` exists
4. **"Channel not found"** - Verify channel ID starts with `UC`

## License

MIT License - Feel free to use and modify.