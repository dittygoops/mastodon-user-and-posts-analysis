import os
import json
from mastodon import Mastodon
from collections import deque
import time
import argparse
from datetime import datetime
import dotenv

def json_serial(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError ("Type %s not serializable" % type(obj))

def collect_posts(mastodon_api):
    posts = {}
    keywords = ["#ai", "#artificialintelligence", "#machinelearning", "#llm", "#generativeAI", "#ChatGPT", "#deeplearning", "#aiethics", "#ml", "#computervision", "#nlp", "#bigdata", "#neuralnetworks", "#datascience"]
    min_posts = 500

    posts_to_process = deque()
    seen_ids = set()

    print("Starting keyword-based data collection")
    
    while len(posts) < min_posts:
        for keyword in keywords:
            print(f"\nDEBUG: Fetching posts for keyword: {keyword}")
            try:
                current_posts = mastodon_api.timeline_hashtag(keyword.replace("#", ""), limit=40)
                for post in current_posts:
                    if post['id'] not in seen_ids:
                        posts[post['id']] = post
                        posts_to_process.append(('post', post['id']))
                        seen_ids.add(post['id'])
                        
                        if 'found_with_hashtags' not in posts[post['id']]:
                            posts[post['id']]['found_with_hashtags'] = []
                        posts[post['id']]['found_with_hashtags'].append(keyword)

                print(f"DEBUG: Found {len(posts_to_process)} unique posts so far from hashtags.")
                
            except Exception as e:
                print(f"DEBUG: Error fetching data for {keyword}: {e}")
        
        if not posts_to_process:
            print("DEBUG: The queue is empty and we have no more keywords to search. Stopping.")
            break

        print(f"\nStarting to process a queue of {len(posts_to_process)} items.")
        while posts_to_process and len(posts) < min_posts:
            item_type, current_id = posts_to_process.pop()

            try:
                if item_type == 'post':
                    post_data = mastodon_api.status(current_id)
                    posts[current_id] = post_data
                    
                    if 'found_with_hashtags' not in posts[current_id]:
                        posts[current_id]['found_with_hashtags'] = []

                    print(f"DEBUG: Collected post {current_id}. Current total: {len(posts)}. Queue size: {len(posts_to_process)}.")

                    if post_data.get('in_reply_to_id') and post_data['in_reply_to_id'] not in seen_ids:
                        posts_to_process.append(('post', post_data['in_reply_to_id']))
                        seen_ids.add(post_data['in_reply_to_id'])
                        print(f"DEBUG: Added reply-to post {post_data['in_reply_to_id']} to the top of the queue.")
                    
                    reblogged_by = mastodon_api.status_reblogged_by(current_id)
                    reblogged_by_ids = [account['id'] for account in reblogged_by]
                    posts[current_id]['reblogged_by_ids'] = reblogged_by_ids
                    
                    for user_id in reblogged_by_ids:
                        if user_id not in seen_ids:
                            posts_to_process.append(('user', user_id))
                            seen_ids.add(user_id)
                            print(f"DEBUG: Added reblogging user {user_id} to the top of the queue.")

                elif item_type == 'user':
                    print(f"\nDEBUG: Processing user {current_id} to find new posts.")
                    user_posts = mastodon_api.account_statuses(current_id, limit=40)
                    for post in user_posts:
                        if post['id'] not in seen_ids:
                            posts_to_process.append(('post', post['id']))
                            seen_ids.add(post['id'])
                            
                            if 'found_with_hashtags' not in posts:
                                posts[post['id']] = post
                                posts[post['id']]['found_with_hashtags'] = []
                            posts[post['id']]['found_with_hashtags'].append(f"from_user_{current_id}")
                    
                time.sleep(0.5)

            except Exception as e:
                print(f"DEBUG: Error collecting item {current_id}: {e}")
            
    print(f"\nFinal post count: {len(posts)}. Goal was {min_posts}.")
    posts_json_file = 'posts.json'
    with open(posts_json_file, 'w') as f:
        json.dump(list(posts.values()), f, indent=4, default=json_serial)
    print(f"Posts saved to {posts_json_file}")

def collect_users(mastodon_api):
    users = {}
    seed_users = ["ai@misskey.io", "ai@drdr.club", "ai@defcon.social", "ai@newsmast.community"]
    min_users = 200

    user_ids_to_process = deque()
    for username in seed_users:
      try:
        account = mastodon_api.account_lookup(username)
        user_id = account['id']
        user_ids_to_process.append(user_id)
      except:
        print("DEBUG: Failed to find account for " + username)
    
    processed_user_ids = set()
    processed_count = 0

    print("Starting user-based data collection")
    while user_ids_to_process and len(users) < min_users:
        current_user_id = user_ids_to_process.popleft()
        
        processed_count += 1
        print(f"\nDEBUG: Processing user {processed_count} from queue. Queue size: {len(user_ids_to_process)}. Users collected so far: {len(users)}")
        print(f"DEBUG: Current user ID being processed: {current_user_id}")

        if current_user_id in processed_user_ids:
          print(f"DEBUG: Skipping user ID {current_user_id} as it's already processed.")
          continue

        processed_user_ids.add(current_user_id)

        try:
          user_profile = mastodon_api.account(current_user_id)

          followers = list(mastodon_api.account_followers(current_user_id, limit=80))
          followers_ids = [account['id'] for account in followers]
          followees = list(mastodon_api.account_following(current_user_id, limit=80))
          followees_ids = [account['id'] for account in followees]
          
          users[current_user_id] = {
            'profile': mastodon_api.account(current_user_id),
            'followers_list': followers_ids,
            'followees_list': followees_ids
          }
          
          print(f"DEBUG: Successfully collected user: {user_profile['acct']}")

          print(f"DEBUG: Found {len(followers)} followers to potentially add.")
          for follower in followers_ids:
              if follower not in processed_user_ids and follower not in user_ids_to_process:
                  user_ids_to_process.append(follower)
                  
          print(f"DEBUG: Found {len(followees)} followees to potentially add.")
          for followee in followees_ids:
              if followee not in processed_user_ids and followee not in user_ids_to_process:
                  user_ids_to_process.append(followee)

        except Exception as e:
            print(f"DEBUG: Error processing user ID {current_user_id}: {e}")
            
        time.sleep(0.25)
    
    print(f"\nDEBUG: Loop finished. Queue is empty: {not user_ids_to_process}. Collected user count reached: {len(users) >= min_users}")

    print(f"Collected {len(users)} users.")
    users_json_file = 'users.json'
    with open(users_json_file, 'w') as f:
        json.dump(users, f, indent=4, default=json_serial)
    print(f"Users saved to {users_json_file}")

def main():
    dotenv.load_dotenv()
    
    access_token = os.getenv("MASTODON_ACCESS_TOKEN")
    
    if not access_token:
        print("Error: MASTODON_ACCESS_TOKEN not found in environment variables.")
        print("Please create a .env file with: MASTODON_ACCESS_TOKEN=your_token_here")
        return
    
    api_base_url = "https://mastodon.social"

    try:
        mastodon_api = Mastodon(
            access_token=access_token,
            api_base_url=api_base_url
        )
        print("Mastodon API authenticated successfully.")
    except Exception as e:
        print(f"Authentication failed: {e}. Please check your credentials and API base URL.")
        return

    collect_posts(mastodon_api)
    collect_users(mastodon_api)

if __name__ == '__main__':
    main()