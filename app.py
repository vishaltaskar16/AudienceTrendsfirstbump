from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import datetime
import requests
import random
import json
import hashlib
import time
import os
import io
import re

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'fallback-secret-key')

# @app.after_request
# def after_request(response):
#     response.headers.add('Access-Control-Allow-Origin', '*')
#     response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
#     response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
#     return response

# Simple user database
users = {
    'admin': {'password': 'admin123', 'name': 'Administrator'},
    'user': {'password': 'user123', 'name': 'John Doe'}
}

# YouTube API Configuration - Use a valid API key
YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
YOUTUBE_API_URL = 'https://www.googleapis.com/youtube/v3/search'
YOUTUBE_VIDEOS_URL = 'https://www.googleapis.com/youtube/v3/videos'

# Cache for consistent data
analysis_cache = {}
trends_cache = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    if username in users and users[username]['password'] == password:
        session['user'] = username
        session['user_name'] = users[username]['name']
        return jsonify({'success': True, 'message': 'Login successful!'})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials!'})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html')

@app.route('/audience-insights')
def audience_insights():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('audience_insights.html')

@app.route('/trends')
def trends():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('trends.html')

@app.route('/analytics')
def analytics():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('analytics.html')

@app.route('/influencers')
def influencers():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('influencers.html')


@app.route('/reports')
def reports():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('reports.html')

@app.route('/profile')
def profile():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('profile.html')

@app.route('/settings')
def settings():
    if 'user' not in session:
        return redirect(url_for('index'))
    return render_template('settings.html')

# API endpoints
@app.route('/api/audience-data', methods=['POST'])
def get_audience_data():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    audience = request.json.get('audience', '')
    
    if not audience:
        return jsonify({'error': 'Audience parameter required'}), 400
    
    # Create cache key for consistent results
    cache_key = hashlib.md5(audience.lower().encode()).hexdigest()
    
    # Return cached data if available (within last hour)
    if cache_key in analysis_cache:
        cached_data, timestamp = analysis_cache[cache_key]
        if time.time() - timestamp < 3600:  # 1 hour cache
            cached_data['cached'] = True
            cached_data['cache_timestamp'] = timestamp
            return jsonify(cached_data)
    
    try:
        # Get YouTube data (enhanced API call)
        youtube_data = get_enhanced_youtube_data(audience)
        
        # Generate consistent mock data for other platforms based on YouTube data
        mock_data = generate_platform_data_from_youtube(audience, youtube_data)
        
        # Combine data
        all_data = {
            'audience': audience,
            'youtube': youtube_data,
            'platforms': mock_data,
            'recommendations': generate_recommendations(youtube_data, mock_data),
            'timestamp': datetime.datetime.now().isoformat(),
            'cached': False
        }
        
        # Cache the results
        analysis_cache[cache_key] = (all_data, time.time())
        
        return jsonify(all_data)
    
    except Exception as e:
        print(f"Error in audience data analysis: {e}")
        return jsonify({
            'error': 'Internal server error during analysis',
            'audience': audience,
            'youtube': generate_enhanced_mock_youtube_data(audience),
            'platforms': generate_fallback_platform_data(audience),
            'recommendations': [],
            'timestamp': datetime.datetime.now().isoformat(),
            'cached': False,
            'note': 'Using fallback data due to server error'
        }), 500

@app.route('/api/trends-data', methods=['POST'])
def get_trends_data():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    platform_filter = data.get('filter', 'all')
    timeframe = data.get('timeframe', 7)
    
    # Create cache key
    cache_key = f"{platform_filter}_{timeframe}"
    
    # Return cached data if available (within 15 minutes for trends)
    if cache_key in trends_cache:
        cached_data, timestamp = trends_cache[cache_key]
        if time.time() - timestamp < 900:  # 15 minutes cache
            cached_data['cached'] = True
            return jsonify(cached_data)
    
    try:
        # Get real YouTube trends
        youtube_trends = get_youtube_trends()
        
        # Generate mock data for other platforms
        mock_trends = generate_mock_social_media_trends()
        
        # Combine and filter data
        all_trends = combine_trends_data(youtube_trends, mock_trends)
        filtered_trends = filter_trends_by_platform(all_trends, platform_filter)
        
        # Generate timeline data
        timeline_data = generate_timeline_data(filtered_trends, timeframe)
        
        # Generate category data
        category_data = generate_category_data(filtered_trends)
        
        # Generate platform distribution
        platform_distribution = generate_platform_distribution(all_trends)
        
        response_data = {
            'trending': filtered_trends,
            'timeline': timeline_data,
            'categories': category_data,
            'platformDistribution': platform_distribution,
            'timestamp': datetime.datetime.now().isoformat(),
            'timeframe': timeframe,
            'platformFilter': platform_filter
        }
        
        # Cache the results
        trends_cache[cache_key] = (response_data, time.time())
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"Error fetching trends data: {e}")
        return jsonify({
            'error': 'Failed to fetch trends data',
            'trending': generate_fallback_trends(),
            'timeline': generate_fallback_timeline(),
            'categories': generate_fallback_categories(),
            'platformDistribution': generate_fallback_distribution(),
            'timestamp': datetime.datetime.now().isoformat()
        }), 500

@app.route('/api/download-report', methods=['POST'])
def download_report():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    audience = data.get('audience', 'Unknown Audience')
    
    # Generate report data
    report_data = {
        'audience': audience,
        'generated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'data': data.get('platform_data', {}),
        'recommendations': data.get('recommendations', [])
    }
    
    return jsonify({
        'success': True,
        'message': 'Report generated successfully',
        'report_data': report_data,
        'download_url': f'/reports/audience_{audience.replace(" ", "_")}_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
    })

@app.route('/api/refresh-data')
def refresh_data():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Clear cache to force fresh data
    analysis_cache.clear()
    trends_cache.clear()
    
    return jsonify({
        'status': 'success',
        'last_updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'message': 'Data refreshed successfully'
    })

@app.route('/api/ai-insights')
def get_ai_insights():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    insights = [
        "AI detects rising interest in sustainable technology, with a 28% increase in mentions across platforms.",
        "Cross-platform analysis shows wellness topics gaining traction, particularly around digital detox practices.",
        "Our AI predicts 'minimalist lifestyle' content will see a surge in engagement over the next 48 hours.",
        "Analysis reveals positive sentiment is highest around climate action initiatives across all platforms.",
        "Emerging trend detected: #GreenTech discussions increased by 45% in the last 6 hours."
    ]
    return jsonify({
        'insight': insights[datetime.datetime.now().second % len(insights)],
        'timestamp': datetime.datetime.now().isoformat()
    })

# Enhanced Helper functions for Audience Insights
def get_enhanced_youtube_data(audience):
    """Fetch enhanced YouTube data with video statistics"""
    # Check if API key is available
    if not YOUTUBE_API_KEY or YOUTUBE_API_KEY == os.getenv('YOUTUBE_API_KEY'):
        print("YouTube API key not configured properly, using mock data")
        return generate_enhanced_mock_youtube_data(audience)
    
    try:
        # Step 1: Search for videos
        search_params = {
            'part': 'snippet',
            'q': audience,
            'type': 'video',
            'maxResults': 8,
            'key': YOUTUBE_API_KEY
        }
        
        print(f"Searching YouTube for: {audience}")
        search_response = requests.get(YOUTUBE_API_URL, params=search_params, timeout=10)
        
        if search_response.status_code != 200:
            error_msg = f"YouTube API search returned status {search_response.status_code}"
            print(error_msg)
            return generate_enhanced_mock_youtube_data(audience)
        
        search_data = search_response.json()
        
        # Check for API errors
        if 'error' in search_data:
            error_msg = f"YouTube API error: {search_data['error'].get('message', 'Unknown error')}"
            print(error_msg)
            return generate_enhanced_mock_youtube_data(audience)
        
        items = search_data.get('items', [])
        
        if not items:
            print("No YouTube videos found for query")
            return generate_enhanced_mock_youtube_data(audience)
        
        # Extract video IDs
        video_ids = []
        for item in items:
            if item.get('id', {}).get('videoId'):
                video_ids.append(item['id']['videoId'])
        
        if not video_ids:
            print("No valid video IDs found")
            return generate_enhanced_mock_youtube_data(audience)
        
        print(f"Found {len(video_ids)} videos, fetching statistics...")
        
        # Step 2: Get video statistics
        videos_params = {
            'part': 'snippet,statistics',
            'id': ','.join(video_ids),
            'key': YOUTUBE_API_KEY
        }
        
        videos_response = requests.get(YOUTUBE_VIDEOS_URL, params=videos_params, timeout=10)
        
        if videos_response.status_code != 200:
            print(f"YouTube videos API returned status {videos_response.status_code}")
            return generate_enhanced_mock_youtube_data(audience)
        
        videos_data = videos_response.json()
        
        if 'error' in videos_data:
            error_msg = f"YouTube videos API error: {videos_data['error'].get('message', 'Unknown error')}"
            print(error_msg)
            return generate_enhanced_mock_youtube_data(audience)
        
        video_items = videos_data.get('items', [])
        
        # Process videos
        videos = []
        total_views = 0
        total_likes = 0
        total_comments = 0
        
        for video in video_items:
            try:
                stats = video.get('statistics', {})
                view_count = int(stats.get('viewCount', 0))
                like_count = int(stats.get('likeCount', 0))
                comment_count = int(stats.get('commentCount', 0))
                
                video_data = {
                    'id': video['id'],
                    'title': video['snippet']['title'],
                    'channelTitle': video['snippet']['channelTitle'],
                    'publishedAt': video['snippet']['publishedAt'],
                    'viewCount': view_count,
                    'likeCount': like_count,
                    'commentCount': comment_count
                }
                
                videos.append(video_data)
                total_views += view_count
                total_likes += like_count
                total_comments += comment_count
                
            except (KeyError, ValueError) as e:
                print(f"Error processing video data: {e}")
                continue
        
        if not videos:
            print("No valid video statistics found")
            return generate_enhanced_mock_youtube_data(audience)
        
        # Calculate metrics
        total_videos = len(videos)
        avg_views = total_views // max(1, total_videos)
        
        # Calculate engagement rate (likes + comments per view)
        total_engagements = total_likes + total_comments
        engagement_rate = min(15, max(2, (total_engagements / max(1, total_views)) * 100))
        
        # Get top channels (unique)
        channel_count = {}
        for video in videos:
            channel = video['channelTitle']
            channel_count[channel] = channel_count.get(channel, 0) + 1
        
        top_channels = sorted(channel_count.keys(), key=lambda x: channel_count[x], reverse=True)[:3]
        
        print(f"YouTube analysis complete: {total_videos} videos, {total_views} total views")
        
        return {
            'total_videos': total_videos,
            'engagement_rate': round(engagement_rate, 2),
            'avg_views': avg_views,
            'growth_trend': random.randint(5, 25),  # Would need historical data for real calculation
            'top_channels': top_channels,
            'search_volume': search_data.get('pageInfo', {}).get('totalResults', total_videos * 100),
            'videos': videos[:6],  # Return top 6 videos for display
            'totals': {
                'total_views': total_views,
                'total_likes': total_likes,
                'total_comments': total_comments
            },
            'success': True,
            'api_used': True
        }
        
    except requests.exceptions.RequestException as e:
        print(f"YouTube API request failed: {e}")
        return generate_enhanced_mock_youtube_data(audience)
    except Exception as e:
        print(f"Unexpected error in YouTube data fetch: {e}")
        return generate_enhanced_mock_youtube_data(audience)

def generate_enhanced_mock_youtube_data(audience):
    """Generate enhanced mock YouTube data when API is unavailable"""
    audience_hash = hashlib.md5(audience.encode()).hexdigest()
    hash_int = int(audience_hash[:8], 16)
    
    total_videos = 8  # Mock number of videos found
    engagement_rate = 3.5 + (hash_int % 1000) / 100
    avg_views = 10000 + (hash_int % 490000)
    
    # Generate mock videos
    videos = []
    total_views = 0
    total_likes = 0
    total_comments = 0
    
    for i in range(6):
        views = avg_views + random.randint(-5000, 5000)
        likes = int(views * (engagement_rate / 1000))
        comments = int(likes * 0.1)  # Assume 10% of likes are comments
        
        videos.append({
            'id': f'mock_video_{i}_{hash_int}',
            'title': f'{audience} Content Example {i+1} - Tips & Guide',
            'channelTitle': f'{audience} Channel {i+1}',
            'publishedAt': (datetime.datetime.now() - datetime.timedelta(days=random.randint(1, 365))).isoformat(),
            'viewCount': views,
            'likeCount': likes,
            'commentCount': comments
        })
        total_views += views
        total_likes += likes
        total_comments += comments
    
    return {
        'total_videos': total_videos,
        'engagement_rate': round(engagement_rate, 2),
        'avg_views': avg_views,
        'growth_trend': 5 + (hash_int % 20),
        'top_channels': [f"{audience} Official", f"Top {audience}", f"{audience} Community"],
        'search_volume': total_videos * 1000,
        'videos': videos,
        'totals': {
            'total_views': total_views,
            'total_likes': total_likes,
            'total_comments': total_comments
        },
        'success': False,
        'api_used': False,
        'note': 'Using enhanced mock data - YouTube API unavailable'
    }

def generate_platform_data_from_youtube(audience, youtube_data):
    """Generate platform data based on YouTube results for consistency"""
    audience_hash = hashlib.md5(audience.encode()).hexdigest()
    hash_int = int(audience_hash[:8], 16)
    
    # Use YouTube views as base for other platforms
    youtube_views = youtube_data.get('totals', {}).get('total_views', 100000)
    base = max(1, youtube_views)
    
    platforms = ['instagram', 'whatsapp', 'linkedin', 'tiktok', 'twitter', 'facebook']
    
    data = {}
    for i, platform in enumerate(platforms):
        platform_hash = (hash_int + i * 1000) % 1000000
        r = (platform_hash % 10000) / 10000  # Random factor 0-1
        
        # Scale platform usage relative to YouTube views (similar to your Next.js logic)
        if platform == 'instagram':
            active_users = int(base * (0.5 + 0.8 * r))
            engagement_rate = round(4.0 + r * 4, 2)
        elif platform == 'whatsapp':
            active_users = int(base * (0.4 + 0.6 * r))
            engagement_rate = round(6.0 + r * 3, 2)
        elif platform == 'tiktok':
            active_users = int(base * (0.6 + 0.9 * r))
            engagement_rate = round(8.0 + r * 4, 2)
        elif platform == 'linkedin':
            active_users = int(base * (0.2 + 0.5 * r))
            engagement_rate = round(3.0 + r * 2, 2)
        else:
            active_users = int(base * (0.3 + 0.7 * r))
            engagement_rate = round(3.5 + r * 3, 2)
        
        data[platform] = {
            'active_users': active_users,
            'engagement_rate': engagement_rate,
            'growth_rate': -5 + (platform_hash % 25),
            'content_volume': 500 + (platform_hash % 19500),
            'demographic_score': 60 + (platform_hash % 35)
        }
    
    return data

def generate_fallback_platform_data(audience):
    """Generate fallback platform data when everything fails"""
    audience_hash = hashlib.md5(audience.encode()).hexdigest()
    hash_int = int(audience_hash[:8], 16)
    
    platforms = ['instagram', 'whatsapp', 'linkedin', 'tiktok', 'twitter', 'facebook']
    
    data = {}
    for i, platform in enumerate(platforms):
        platform_hash = (hash_int + i * 1000) % 1000000
        data[platform] = {
            'active_users': 10000 + (platform_hash % 490000),
            'engagement_rate': round(2.0 + (platform_hash % 650) / 100, 2),
            'growth_rate': -5 + (platform_hash % 25),
            'content_volume': 500 + (platform_hash % 19500),
            'demographic_score': 60 + (platform_hash % 35)
        }
    
    return data

def generate_recommendations(youtube_data, platform_data):
    """Generate consistent platform recommendations based on data"""
    try:
        scores = {}
        
        for platform, data in platform_data.items():
            score = (
                data['engagement_rate'] * 0.3 +
                max(0, data['growth_rate']) * 0.2 +
                data['demographic_score'] * 0.2 +
                min(100, data['active_users'] / 5000) * 0.3
            )
            scores[platform] = score
        
        youtube_score = (
            youtube_data['engagement_rate'] * 0.4 +
            youtube_data['growth_trend'] * 0.3 +
            min(100, youtube_data['search_volume'] / 10000) * 0.3
        )
        scores['youtube'] = youtube_score
        
        sorted_platforms = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        
        recommendations = []
        for platform, score in sorted_platforms[:3]:
            if platform == 'youtube':
                platform_data = youtube_data
                platform_name = 'YouTube'
            else:
                platform_data = platform_data[platform]
                platform_name = platform.capitalize()
            
            recommendations.append({
                'platform': platform_name,
                'score': round(score, 2),
                'reason': get_recommendation_reason(platform_name, platform_data)
            })
        
        return recommendations
    
    except Exception as e:
        print(f"Error generating recommendations: {e}")
        # Return basic recommendations
        return [
            {
                'platform': 'YouTube',
                'score': 85.0,
                'reason': 'Strong performance across key metrics'
            },
            {
                'platform': 'Instagram',
                'score': 72.0,
                'reason': 'Good engagement and visual content potential'
            },
            {
                'platform': 'TikTok',
                'score': 68.0,
                'reason': 'Growing platform with viral potential'
            }
        ]

def get_recommendation_reason(platform, data):
    reasons = {
        'YouTube': f"High engagement rate ({data.get('engagement_rate', 0)}%) and strong growth trend ({data.get('growth_trend', 0)}%)",
        'Instagram': f"Excellent visual content performance ({data.get('engagement_rate', 0)}% engagement) and high user engagement",
        'WhatsApp': f"Strong community building potential with {data.get('active_users', 0):,} active users",
        'LinkedIn': f"Professional audience with {data.get('demographic_score', 0)}% demographic match score",
        'TikTok': f"Rapid growth ({data.get('growth_rate', 0)}%) and viral content potential",
        'Twitter': f"Real-time engagement and {data.get('content_volume', 0):,} content pieces monthly",
        'Facebook': f"Broad audience reach ({data.get('active_users', 0):,} users) and advanced targeting options"
    }
    return reasons.get(platform, f"Strong performance across key metrics (Score: {data.get('demographic_score', 0)})")

# Trends Data Functions
def get_youtube_trends():
    """Fetch real YouTube trending videos"""
    try:
        # Use the YouTube API to get trending videos
        params = {
            'part': 'snippet,statistics',
            'chart': 'mostPopular',
            'regionCode': 'US',
            'maxResults': 20,
            'key': YOUTUBE_API_KEY
        }
        
        response = requests.get('https://www.googleapis.com/youtube/v3/videos', 
                              params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return process_youtube_trending_data(data)
        else:
            print(f"YouTube API returned status {response.status_code}")
            return generate_mock_youtube_trends()
            
    except Exception as e:
        print(f"Error fetching YouTube trends: {e}")
        return generate_mock_youtube_trends()

def process_youtube_trending_data(data):
    """Process YouTube API response into trend format"""
    trends = []
    
    for i, item in enumerate(data.get('items', [])[:10]):
        snippet = item.get('snippet', {})
        stats = item.get('statistics', {})
        
        # Extract keywords from title for trend naming
        title = snippet.get('title', '')
        trend_name = extract_trend_from_title(title)
        
        trends.append({
            'rank': i + 1,
            'name': trend_name,
            'platform': 'youtube',
            'growth': f"{random.randint(150, 400)}%",
            'posts': f"{format_number(int(stats.get('viewCount', 0)))}",
            'views': int(stats.get('viewCount', 0)),
            'likes': int(stats.get('likeCount', 0)),
            'comments': int(stats.get('commentCount', 0)),
            'published_at': snippet.get('publishedAt', ''),
            'color': get_trend_color(i),
            'category': categorize_trend(trend_name)
        })
    
    return trends

def extract_trend_from_title(title):
    """Extract meaningful trend names from video titles"""
    # Common words to exclude
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
    
    # Remove special characters and split
    words = re.sub(r'[^\w\s]', '', title.lower()).split()
    
    # Filter stop words and get meaningful words
    meaningful_words = [w for w in words if w not in stop_words and len(w) > 2]
    
    if meaningful_words:
        # Return 2-3 word phrase
        phrase_length = min(3, len(meaningful_words))
        trend_name = ' '.join(meaningful_words[:phrase_length]).title()
        return trend_name
    else:
        return "Current Trend"

def generate_mock_social_media_trends():
    """Generate mock trends for other social media platforms"""
    platforms = ['instagram', 'twitter', 'tiktok']
    all_trends = []
    
    # Common trend topics
    trend_topics = [
        "Sustainable Fashion", "AI Technology", "Home Workouts", "Plant-Based Recipes",
        "Digital Detox", "Climate Action", "Remote Work", "Mental Wellness",
        "Electric Vehicles", "Space Exploration", "Renewable Energy", "Smart Homes",
        "NFT Art", "Cryptocurrency", "Virtual Reality", "Sustainable Tech"
    ]
    
    for platform in platforms:
        # Shuffle topics for variety
        random.shuffle(trend_topics)
        
        for i in range(5):  # 5 trends per platform
            topic = trend_topics[i]
            all_trends.append({
                'rank': i + 1,
                'name': topic,
                'platform': platform,
                'growth': f"{random.randint(100, 350)}%",
                'posts': f"{random.randint(10, 50)}K",
                'views': random.randint(50000, 500000),
                'engagement': random.randint(1000, 50000),
                'mentions': random.randint(5000, 100000),
                'color': get_trend_color(i),
                'category': categorize_trend(topic)
            })
    
    return all_trends

def generate_mock_youtube_trends():
    """Generate mock YouTube trends when API fails"""
    youtube_topics = [
        "Tech Product Reviews", "Gaming Highlights", "Cooking Tutorials",
        "Fitness Challenges", "Travel Vlogging", "Educational Content",
        "Music Covers", "Comedy Skits", "DIY Projects", "Science Experiments"
    ]
    
    trends = []
    for i, topic in enumerate(youtube_topics[:5]):
        trends.append({
            'rank': i + 1,
            'name': topic,
            'platform': 'youtube',
            'growth': f"{random.randint(200, 500)}%",
            'posts': f"{random.randint(20, 100)}K",
            'views': random.randint(100000, 1000000),
            'likes': random.randint(5000, 50000),
            'comments': random.randint(500, 5000),
            'color': get_trend_color(i),
            'category': categorize_trend(topic)
        })
    
    return trends

def combine_trends_data(youtube_trends, mock_trends):
    """Combine YouTube and mock trends"""
    all_trends = youtube_trends + mock_trends
    
    # Re-rank all trends
    for i, trend in enumerate(all_trends):
        trend['rank'] = i + 1
    
    return all_trends

def filter_trends_by_platform(trends, platform_filter):
    """Filter trends by platform"""
    if platform_filter == 'all':
        return trends[:10]  # Return top 10 across all platforms
    
    return [t for t in trends if t['platform'] == platform_filter][:10]

def generate_timeline_data(trends, timeframe):
    """Generate timeline data for charts"""
    timeline_data = []
    
    # Generate time labels based on timeframe
    if timeframe == 1:  # 24 hours
        time_labels = [f"{h}:00" for h in range(0, 24, 3)]
    else:  # 7 days
        time_labels = [f"Day {i+1}" for i in range(7)]
    
    for trend in trends[:5]:  # Top 5 trends for timeline
        # Generate realistic timeline data
        base_views = trend.get('views', 100000)
        views_data = generate_timeline_values(base_views, len(time_labels))
        
        engagement_data = generate_timeline_values(
            trend.get('engagement', 10000), len(time_labels)
        )
        
        mentions_data = generate_timeline_values(
            trend.get('mentions', 5000), len(time_labels)
        )
        
        timeline_data.append({
            'name': trend['name'],
            'timeLabels': time_labels,
            'views': views_data,
            'engagement': engagement_data,
            'mentions': mentions_data,
            'color': trend['color']
        })
    
    return timeline_data

def generate_timeline_values(base_value, data_points):
    """Generate realistic timeline values with growth trend"""
    values = []
    current = base_value * 0.3  # Start lower
    
    for i in range(data_points):
        # Add some randomness but overall growth
        growth = random.uniform(1.1, 1.3)
        current = current * growth + random.uniform(-0.1, 0.1) * current
        values.append(int(current))
    
    return values

def generate_category_data(trends):
    """Generate category performance data"""
    categories = {}
    
    for trend in trends:
        category = trend['category']
        if category not in categories:
            categories[category] = 0
        categories[category] += trend.get('views', 0) // 1000  # Normalize
    
    # Convert to list format
    category_list = [{'name': cat, 'score': score} 
                    for cat, score in categories.items()]
    
    return sorted(category_list, key=lambda x: x['score'], reverse=True)

def generate_platform_distribution(trends):
    """Generate platform distribution data"""
    distribution = {}
    
    for trend in trends:
        platform = trend['platform']
        if platform not in distribution:
            distribution[platform] = 0
        distribution[platform] += 1
    
    # Convert to percentages
    total = sum(distribution.values())
    return {platform: round((count / total) * 100, 1) 
            for platform, count in distribution.items()}

def categorize_trend(trend_name):
    """Categorize trends into broad categories"""
    categories = {
        'Technology': ['ai', 'tech', 'digital', 'software', 'hardware', 'gadget', 'smart'],
        'Health': ['fitness', 'workout', 'wellness', 'health', 'diet', 'nutrition'],
        'Lifestyle': ['fashion', 'home', 'travel', 'beauty', 'style', 'design'],
        'Entertainment': ['music', 'game', 'movie', 'show', 'comedy', 'entertainment'],
        'Education': ['learn', 'tutorial', 'education', 'study', 'course', 'how to'],
        'Business': ['business', 'money', 'finance', 'invest', 'market', 'startup']
    }
    
    trend_lower = trend_name.lower()
    
    for category, keywords in categories.items():
        if any(keyword in trend_lower for keyword in keywords):
            return category
    
    return 'Other'

def get_trend_color(index):
    """Get consistent colors for trends"""
    colors = ['#4cc9f0', '#4361ee', '#f72585', '#7209b7', '#3a0ca3', 
              '#4ea8de', '#560bad', '#b5179e', '#4895ef', '#3f37c9']
    return colors[index % len(colors)]

def format_number(num):
    """Format large numbers with K, M suffixes"""
    if num >= 1000000:
        return f"{num/1000000:.1f}M"
    elif num >= 1000:
        return f"{num/1000:.1f}K"
    return str(num)

# Fallback data generators
def generate_fallback_trends():
    return [
        {'rank': 1, 'name': 'Sustainable Fashion', 'growth': '325%', 'platform': 'youtube', 'posts': '42K'},
        {'rank': 2, 'name': 'AI Technology', 'growth': '278%', 'platform': 'twitter', 'posts': '38K'},
        {'rank': 3, 'name': 'Home Workouts', 'growth': '245%', 'platform': 'instagram', 'posts': '35K'},
        {'rank': 4, 'name': 'Plant-Based Recipes', 'growth': '198%', 'platform': 'youtube', 'posts': '28K'},
        {'rank': 5, 'name': 'Digital Detox', 'growth': '167%', 'platform': 'tiktok', 'posts': '24K'}
    ]

def generate_fallback_timeline():
    return [{
        'name': 'Sample Trend',
        'timeLabels': ['6am', '9am', '12pm', '3pm', '6pm', '9pm', '12am'],
        'views': [65, 70, 75, 72, 78, 80, 85],
        'engagement': [45, 50, 55, 52, 58, 60, 65],
        'mentions': [25, 30, 35, 32, 38, 40, 45],
        'color': '#4361ee'
    }]

def generate_fallback_categories():
    return [
        {'name': 'Fashion', 'score': 85},
        {'name': 'Technology', 'score': 78},
        {'name': 'Health', 'score': 72},
        {'name': 'Food', 'score': 68},
        {'name': 'Lifestyle', 'score': 65},
        {'name': 'Entertainment', 'score': 60}
    ]

def generate_fallback_distribution():
    return {
        'youtube': 35,
        'instagram': 25,
        'twitter': 20,
        'tiktok': 15,
        'linkedin': 5
    }

# Add to app.py after the existing routes

@app.route('/api/influencers-data', methods=['POST'])
def get_influencers_data():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    platform_filter = data.get('filter', 'all')
    sort_by = data.get('sort_by', 'followers')
    
    # Create cache key
    cache_key = f"influencers_{platform_filter}_{sort_by}"
    
    # Return cached data if available (within 30 minutes)
    if cache_key in analysis_cache:
        cached_data, timestamp = analysis_cache[cache_key]
        if time.time() - timestamp < 1800:  # 30 minutes cache
            cached_data['cached'] = True
            return jsonify(cached_data)
    
    try:
        # Get real YouTube influencers
        youtube_influencers = get_youtube_influencers()
        
        # Generate mock data for other platforms
        mock_influencers = generate_mock_social_media_influencers()
        
        # Combine data
        all_influencers = combine_influencers_data(youtube_influencers, mock_influencers)
        
        # Filter and sort data
        filtered_influencers = filter_influencers_by_platform(all_influencers, platform_filter)
        sorted_influencers = sort_influencers(filtered_influencers, sort_by)
        
        # Generate platform distribution
        platform_distribution = generate_influencers_platform_distribution(all_influencers)
        
        # Generate trending topics
        trending_topics = generate_influencer_trending_topics(all_influencers)
        
        response_data = {
            'influencers': sorted_influencers[:20],  # Limit to top 20
            'platformDistribution': platform_distribution,
            'trendingTopics': trending_topics,
            'totalCount': len(sorted_influencers),
            'timestamp': datetime.datetime.now().isoformat(),
            'platformFilter': platform_filter,
            'sortBy': sort_by
        }
        
        # Cache the results
        analysis_cache[cache_key] = (response_data, time.time())
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"Error fetching influencers data: {e}")
        return jsonify({
            'error': 'Failed to fetch influencers data',
            'influencers': generate_fallback_influencers(),
            'platformDistribution': generate_fallback_influencer_distribution(),
            'trendingTopics': generate_fallback_trending_topics(),
            'timestamp': datetime.datetime.now().isoformat()
        }), 500

# Add these new helper functions to app.py

def get_youtube_influencers():
    """Fetch real YouTube influencers/channels"""
    try:
        # Search for popular channels in different categories
        categories = ['technology', 'lifestyle', 'education', 'entertainment', 'gaming']
        all_influencers = []
        
        for category in categories:
            try:
                search_params = {
                    'part': 'snippet',
                    'q': category,
                    'type': 'channel',
                    'maxResults': 10,
                    'key': YOUTUBE_API_KEY
                }
                
                response = requests.get(YOUTUBE_API_URL, params=search_params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    influencers = process_youtube_channels(data, category)
                    all_influencers.extend(influencers)
                    
            except Exception as e:
                print(f"Error fetching YouTube influencers for {category}: {e}")
                continue
        
        # If no influencers found, generate mock data
        if not all_influencers:
            return generate_mock_youtube_influencers()
            
        return all_influencers[:15]  # Limit to 15 real influencers
        
    except Exception as e:
        print(f"Error in YouTube influencers fetch: {e}")
        return generate_mock_youtube_influencers()

def process_youtube_channels(data, category):
    """Process YouTube API response into influencer format"""
    influencers = []
    
    for i, item in enumerate(data.get('items', [])):
        snippet = item.get('snippet', {})
        channel_id = item.get('id', {}).get('channelId')
        
        if not channel_id:
            continue
            
        # Get channel statistics
        try:
            stats_params = {
                'part': 'statistics',
                'id': channel_id,
                'key': YOUTUBE_API_KEY
            }
            
            stats_response = requests.get(YOUTUBE_VIDEOS_URL, params=stats_params, timeout=5)
            stats_data = stats_response.json() if stats_response.status_code == 200 else {}
            stats = stats_data.get('items', [{}])[0].get('statistics', {}) if stats_data.get('items') else {}
            
        except:
            stats = {}
        
        # Generate influencer data
        subscriber_count = int(stats.get('subscriberCount', 0)) if stats.get('subscriberCount') else random.randint(50000, 5000000)
        view_count = int(stats.get('viewCount', 0)) if stats.get('viewCount') else random.randint(100000, 10000000)
        video_count = int(stats.get('videoCount', 0)) if stats.get('videoCount') else random.randint(10, 1000)
        
        # Calculate engagement rate (estimated)
        engagement_rate = min(15, max(1, (subscriber_count / max(1, view_count)) * 10000))
        
        influencer = {
            'id': channel_id,
            'name': snippet.get('title', 'Unknown Channel'),
            'handle': snippet.get('channelTitle', ''),
            'description': snippet.get('description', '')[:100] + '...' if snippet.get('description') else f"Popular {category} content creator",
            'platform': 'youtube',
            'category': category.title(),
            'followers': subscriber_count,
            'engagement_rate': round(engagement_rate, 2),
            'total_views': view_count,
            'video_count': video_count,
            'avatar': snippet.get('thumbnails', {}).get('default', {}).get('url', f'https://i.pravatar.cc/100?img={random.randint(1, 70)}'),
            'impact': calculate_impact_score(subscriber_count, engagement_rate),
            'verified': random.choice([True, False, True])  # Higher chance of verified
        }
        
        influencers.append(influencer)
    
    return influencers

def generate_mock_youtube_influencers():
    """Generate mock YouTube influencers when API fails"""
    youtube_categories = ['Technology', 'Gaming', 'Education', 'Entertainment', 'Lifestyle']
    influencers = []
    
    for i in range(10):
        category = random.choice(youtube_categories)
        followers = random.randint(100000, 5000000)
        engagement_rate = random.uniform(2.0, 12.0)
        
        influencers.append({
            'id': f'mock_yt_{i}',
            'name': f'{category} Creator {i+1}',
            'handle': f'@{category.lower()}_expert_{i+1}',
            'description': f'Creating amazing {category.lower()} content for my audience',
            'platform': 'youtube',
            'category': category,
            'followers': followers,
            'engagement_rate': round(engagement_rate, 2),
            'total_views': followers * random.randint(5, 20),
            'video_count': random.randint(50, 500),
            'avatar': f'https://i.pravatar.cc/100?img={i+30}',
            'impact': calculate_impact_score(followers, engagement_rate),
            'verified': random.choice([True, False])
        })
    
    return influencers

def generate_mock_social_media_influencers():
    """Generate mock influencers for other social media platforms"""
    platforms = ['instagram', 'tiktok', 'twitter']
    categories = ['Fashion', 'Beauty', 'Fitness', 'Food', 'Travel', 'Business', 'Lifestyle']
    all_influencers = []
    
    for platform in platforms:
        for i in range(8):  # 8 influencers per platform
            category = random.choice(categories)
            
            if platform == 'instagram':
                followers = random.randint(50000, 3000000)
                engagement_rate = random.uniform(3.0, 8.0)
            elif platform == 'tiktok':
                followers = random.randint(100000, 5000000)
                engagement_rate = random.uniform(5.0, 15.0)
            else:  # twitter
                followers = random.randint(10000, 1000000)
                engagement_rate = random.uniform(2.0, 6.0)
            
            influencer = {
                'id': f'mock_{platform}_{i}',
                'name': f'{category} Influencer {i+1}',
                'handle': f'@{category.lower()}_{platform}_{i+1}',
                'description': f'{category} content creator and influencer on {platform}',
                'platform': platform,
                'category': category,
                'followers': followers,
                'engagement_rate': round(engagement_rate, 2),
                'total_views': 0,
                'video_count': 0,
                'post_count': random.randint(100, 2000),
                'avatar': f'https://i.pravatar.cc/100?img={i+40}',
                'impact': calculate_impact_score(followers, engagement_rate),
                'verified': random.choice([True, False])
            }
            
            all_influencers.append(influencer)
    
    return all_influencers

def calculate_impact_score(followers, engagement_rate):
    """Calculate influencer impact score"""
    follower_score = min(100, (followers / 5000000) * 100)  # Max 5M followers = 100 points
    engagement_score = min(100, engagement_rate * 10)  # Max 10% engagement = 100 points
    
    impact_score = (follower_score * 0.4) + (engagement_score * 0.6)
    
    if impact_score >= 80:
        return 'High'
    elif impact_score >= 60:
        return 'Medium'
    else:
        return 'Low'

def combine_influencers_data(youtube_influencers, mock_influencers):
    """Combine YouTube and mock influencers"""
    return youtube_influencers + mock_influencers

def filter_influencers_by_platform(influencers, platform_filter):
    """Filter influencers by platform"""
    if platform_filter == 'all':
        return influencers
    
    return [inf for inf in influencers if inf['platform'] == platform_filter]

def sort_influencers(influencers, sort_by):
    """Sort influencers by specified criteria"""
    if sort_by == 'followers':
        return sorted(influencers, key=lambda x: x['followers'], reverse=True)
    elif sort_by == 'engagement':
        return sorted(influencers, key=lambda x: x['engagement_rate'], reverse=True)
    elif sort_by == 'impact':
        impact_order = {'High': 3, 'Medium': 2, 'Low': 1}
        return sorted(influencers, key=lambda x: (impact_order[x['impact']], x['followers']), reverse=True)
    else:
        return influencers

def generate_influencers_platform_distribution(influencers):
    """Generate platform distribution data for influencers"""
    distribution = {}
    
    for influencer in influencers:
        platform = influencer['platform']
        if platform not in distribution:
            distribution[platform] = 0
        distribution[platform] += 1
    
    # Convert to percentages
    total = sum(distribution.values())
    return {platform: round((count / total) * 100, 1) 
            for platform, count in distribution.items()}

def generate_influencer_trending_topics(influencers):
    """Generate trending topics based on influencer categories"""
    category_count = {}
    
    for influencer in influencers:
        category = influencer['category']
        if category not in category_count:
            category_count[category] = 0
        category_count[category] += influencer['followers'] // 1000  # Weight by followers
    
    # Get top 5 categories
    top_categories = sorted(category_count.items(), key=lambda x: x[1], reverse=True)[:5]
    
    trending_topics = []
    for i, (category, score) in enumerate(top_categories):
        trending_topics.append({
            'rank': i + 1,
            'name': f"{category} Content",
            'posts': f"{random.randint(20, 100)}K",
            'score': int(score)
        })
    
    return trending_topics

# Fallback data generators
def generate_fallback_influencers():
    return [
        {
            'id': 'fallback_1',
            'name': 'EcoWarrior',
            'handle': 'Sustainability Advocate',
            'platform': 'youtube',
            'followers': 2400000,
            'engagement_rate': 8.2,
            'impact': 'High',
            'category': 'Lifestyle',
            'avatar': 'https://i.pravatar.cc/100?img=1'
        },
        {
            'id': 'fallback_2', 
            'name': 'TechGuru',
            'handle': 'AI & Tech Reviewer',
            'platform': 'youtube',
            'followers': 3100000,
            'engagement_rate': 6.7,
            'impact': 'High',
            'category': 'Technology',
            'avatar': 'https://i.pravatar.cc/100?img=2'
        }
    ]

def generate_fallback_influencer_distribution():
    return {
        'youtube': 40,
        'instagram': 25,
        'tiktok': 20,
        'twitter': 15
    }

def generate_fallback_trending_topics():
    return [
        {'rank': 1, 'name': 'Sustainable Technology', 'posts': '42K'},
        {'rank': 2, 'name': 'AI Ethics & Regulations', 'posts': '38K'},
        {'rank': 3, 'name': 'Mental Health Awareness', 'posts': '35K'}
    ]

# Add these routes to app.py after the existing routes

@app.route('/api/dashboard-stats')
def get_dashboard_stats():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        # Get real YouTube stats
        youtube_stats = get_youtube_dashboard_stats()
        
        # Get mock stats for other platforms
        platform_stats = generate_platform_dashboard_stats()
        
        # Combine stats
        stats = {
            'youtube': youtube_stats,
            'platforms': platform_stats,
            'total_reach': calculate_total_reach(youtube_stats, platform_stats),
            'engagement_rate': calculate_overall_engagement(youtube_stats, platform_stats),
            'growth_metrics': generate_growth_metrics(),
            'recent_activity': generate_recent_activity(),
            'system_status': get_system_status(),
            'timestamp': datetime.datetime.now().isoformat()
        }
        
        return jsonify(stats)
        
    except Exception as e:
        print(f"Error fetching dashboard stats: {e}")
        return jsonify(generate_fallback_dashboard_stats()), 500

@app.route('/api/dashboard-charts')
def get_dashboard_charts():
    if 'user' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        charts_data = {
            'trend_performance': generate_trend_performance_data(),
            'platform_distribution': generate_platform_distribution_data(),
            'demographics': generate_demographic_data(),
            'engagement_timeline': generate_engagement_timeline()
        }
        
        return jsonify(charts_data)
        
    except Exception as e:
        print(f"Error fetching dashboard charts: {e}")
        return jsonify(generate_fallback_chart_data()), 500

# Dashboard Helper Functions
def get_youtube_dashboard_stats():
    """Get real YouTube statistics for dashboard"""
    try:
        # Get trending videos to calculate stats
        trending_videos = get_youtube_trends()
        
        if not trending_videos:
            return generate_mock_youtube_stats()
        
        total_views = sum(video.get('views', 0) for video in trending_videos)
        total_engagement = sum(video.get('likes', 0) + video.get('comments', 0) for video in trending_videos)
        avg_engagement_rate = (total_engagement / max(1, total_views)) * 100
        
        return {
            'total_views': total_views,
            'engagement_rate': round(avg_engagement_rate, 2),
            'videos_analyzed': len(trending_videos),
            'top_trending': trending_videos[0]['name'] if trending_videos else 'No trends',
            'growth': random.randint(5, 25),
            'success': True
        }
        
    except Exception as e:
        print(f"Error getting YouTube dashboard stats: {e}")
        return generate_mock_youtube_stats()

def generate_mock_youtube_stats():
    """Generate mock YouTube stats when API fails"""
    return {
        'total_views': random.randint(2000000, 5000000),
        'engagement_rate': round(random.uniform(3.0, 8.0), 2),
        'videos_analyzed': random.randint(50, 200),
        'top_trending': random.choice(['Sustainable Tech', 'AI Innovations', 'Digital Wellness']),
        'growth': random.randint(5, 25),
        'success': False
    }

def generate_platform_dashboard_stats():
    """Generate mock stats for other platforms"""
    platforms = ['instagram', 'twitter', 'whatsapp', 'tiktok', 'linkedin']
    
    stats = {}
    for platform in platforms:
        if platform == 'instagram':
            stats[platform] = {
                'engagements': random.randint(200000, 300000),
                'mentions': random.randint(50000, 150000),
                'growth': random.randint(8, 20),
                'engagement_rate': round(random.uniform(4.0, 7.0), 2)
            }
        elif platform == 'twitter':
            stats[platform] = {
                'engagements': random.randint(150000, 250000),
                'mentions': random.randint(80000, 180000),
                'growth': random.randint(5, 18),
                'engagement_rate': round(random.uniform(3.0, 6.0), 2)
            }
        elif platform == 'whatsapp':
            stats[platform] = {
                'engagements': random.randint(50000, 100000),
                'shares': random.randint(20000, 80000),
                'growth': random.randint(10, 30),
                'engagement_rate': round(random.uniform(6.0, 12.0), 2)
            }
        elif platform == 'tiktok':
            stats[platform] = {
                'engagements': random.randint(300000, 600000),
                'views': random.randint(1000000, 3000000),
                'growth': random.randint(15, 40),
                'engagement_rate': round(random.uniform(8.0, 15.0), 2)
            }
        else:  # linkedin
            stats[platform] = {
                'engagements': random.randint(50000, 120000),
                'impressions': random.randint(200000, 500000),
                'growth': random.randint(3, 12),
                'engagement_rate': round(random.uniform(2.0, 5.0), 2)
            }
    
    return stats

def calculate_total_reach(youtube_stats, platform_stats):
    """Calculate total reach across all platforms"""
    total = youtube_stats.get('total_views', 0)
    
    # Add platform-specific metrics
    if 'instagram' in platform_stats:
        total += platform_stats['instagram'].get('engagements', 0)
    if 'twitter' in platform_stats:
        total += platform_stats['twitter'].get('mentions', 0) * 10  # Estimate reach
    if 'tiktok' in platform_stats:
        total += platform_stats['tiktok'].get('views', 0)
    if 'linkedin' in platform_stats:
        total += platform_stats['linkedin'].get('impressions', 0)
    
    return total

def calculate_overall_engagement(youtube_stats, platform_stats):
    """Calculate overall engagement rate"""
    rates = [youtube_stats.get('engagement_rate', 0)]
    
    for platform in platform_stats.values():
        rates.append(platform.get('engagement_rate', 0))
    
    return round(sum(rates) / len(rates), 2)

def generate_growth_metrics():
    """Generate growth metrics for dashboard"""
    return {
        'total_reach': {'value': f'{random.randint(2, 4)}.{random.randint(1, 9)}M', 'change': f'+{random.randint(8, 18)}%', 'trend': 'up'},
        'engagement_rate': {'value': f'{random.randint(4, 6)}.{random.randint(1, 9)}%', 'change': f'+{random.randint(2, 8)}%', 'trend': 'up'},
        'content_shares': {'value': f'{random.randint(40, 60)}K', 'change': f'+{random.randint(12, 25)}%', 'trend': 'up'},
        'new_followers': {'value': f'{random.randint(10, 15)}.{random.randint(1, 9)}K', 'change': f'+{random.randint(5, 15)}%', 'trend': 'up'}
    }

def generate_recent_activity():
    """Generate recent activity data"""
    activities = [
        {
            'icon': 'youtube',
            'color': 'danger',
            'text': 'New viral video trend detected in sustainable tech',
            'time': '5 min ago'
        },
        {
            'icon': 'instagram',
            'color': 'primary',
            'text': 'Influencer campaign showing 45% engagement boost',
            'time': '1 hour ago'
        },
        {
            'icon': 'twitter',
            'color': 'info',
            'text': 'Trending topic #GreenTech gaining momentum',
            'time': '2 hours ago'
        },
        {
            'icon': 'whatsapp',
            'color': 'success',
            'text': 'Community engagement increased by 28%',
            'time': '3 hours ago'
        }
    ]
    
    return activities

def get_system_status():
    """Get system status information"""
    return [
        {'name': 'YouTube API', 'status': 'active', 'icon': 'check-circle', 'color': 'success'},
        {'name': 'Data Processing', 'status': 'active', 'icon': 'check-circle', 'color': 'success'},
        {'name': 'AI Analysis', 'status': 'active', 'icon': 'check-circle', 'color': 'success'},
        {'name': 'Report Generation', 'status': 'active', 'icon': 'check-circle', 'color': 'success'}
    ]

def generate_trend_performance_data():
    """Generate trend performance data for charts"""
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    
    # Generate realistic data based on current time
    base_values = {
        'youtube': random.randint(60, 70),
        'instagram': random.randint(65, 75),
        'twitter': random.randint(55, 65)
    }
    
    return {
        'labels': days,
        'datasets': [
            {
                'label': 'YouTube',
                'data': [base_values['youtube'] + random.randint(-5, 10) for _ in days],
                'borderColor': '#FF0000',
                'backgroundColor': 'rgba(255, 0, 0, 0.1)',
                'tension': 0.3
            },
            {
                'label': 'Instagram',
                'data': [base_values['instagram'] + random.randint(-5, 8) for _ in days],
                'borderColor': '#E1306C',
                'backgroundColor': 'rgba(225, 48, 108, 0.1)',
                'tension': 0.3
            },
            {
                'label': 'Twitter',
                'data': [base_values['twitter'] + random.randint(-5, 8) for _ in days],
                'borderColor': '#1DA1F2',
                'backgroundColor': 'rgba(29, 161, 242, 0.1)',
                'tension': 0.3
            }
        ]
    }

def generate_platform_distribution_data():
    """Generate platform distribution data"""
    return {
        'labels': ['YouTube', 'Instagram', 'Twitter', 'WhatsApp', 'LinkedIn'],
        'datasets': [{
            'data': [35, 25, 20, 15, 5],
            'backgroundColor': [
                '#FF0000', '#E1306C', '#1DA1F2', '#25D366', '#0A66C2'
            ]
        }]
    }

def generate_demographic_data():
    """Generate demographic data"""
    age_groups = ['18-24', '25-34', '35-44', '45-54', '55+']
    
    return {
        'labels': age_groups,
        'datasets': [{
            'label': 'Audience Distribution',
            'data': [25, 35, 20, 12, 8],
            'backgroundColor': '#4361ee'
        }]
    }

def generate_engagement_timeline():
    """Generate engagement timeline data"""
    hours = ['6am', '9am', '12pm', '3pm', '6pm', '9pm']
    
    return {
        'labels': hours,
        'datasets': [
            {
                'label': 'Engagement',
                'data': [45, 65, 80, 75, 85, 70],
                'borderColor': '#4361ee',
                'backgroundColor': 'rgba(67, 97, 238, 0.1)'
            }
        ]
    }

def generate_fallback_dashboard_stats():
    """Generate fallback dashboard stats"""
    return {
        'youtube': {'total_views': 3200000, 'engagement_rate': 4.8, 'growth': 12},
        'platforms': {
            'instagram': {'engagements': 245000, 'growth': 15},
            'twitter': {'mentions': 189000, 'growth': 8},
            'whatsapp': {'shares': 56000, 'growth': 22},
            'tiktok': {'views': 2800000, 'growth': 35}
        },
        'total_reach': 8500000,
        'engagement_rate': 5.2,
        'growth_metrics': {
            'total_reach': {'value': '2.4M', 'change': '+12%', 'trend': 'up'},
            'engagement_rate': {'value': '4.8%', 'change': '+3%', 'trend': 'up'},
            'content_shares': {'value': '45K', 'change': '+18%', 'trend': 'up'},
            'new_followers': {'value': '12.5K', 'change': '+7%', 'trend': 'up'}
        }
    }

def generate_fallback_chart_data():
    """Generate fallback chart data"""
    return {
        'trend_performance': {
            'labels': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
            'datasets': [
                {'label': 'YouTube', 'data': [65, 75, 80, 82, 85, 88, 90]},
                {'label': 'Instagram', 'data': [70, 72, 75, 78, 80, 82, 85]},
                {'label': 'Twitter', 'data': [60, 65, 68, 72, 75, 78, 80]}
            ]
        },
        'platform_distribution': {
            'labels': ['YouTube', 'Instagram', 'Twitter', 'WhatsApp', 'LinkedIn'],
            'datasets': [{'data': [35, 25, 20, 15, 5]}]
        },
        'demographics': {
            'labels': ['18-24', '25-34', '35-44', '45-54', '55+'],
            'datasets': [{'label': 'Audience Distribution', 'data': [25, 35, 20, 12, 8]}]
        }
    }

# Netlify serverless compatibility
# def handler(event, context):
#     from flask import Request
#     from flask import jsonify
    
#     # This would be handled by Netlify Functions in production
#     return {
#         'statusCode': 200,
#         'body': json.dumps({'message': 'Flask app running on Netlify'})
#     }

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
