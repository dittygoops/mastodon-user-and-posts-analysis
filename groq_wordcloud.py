from groq import Groq
import os
import json
import dotenv
from bs4 import BeautifulSoup
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from collections import Counter
import re

dotenv.load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key)

prompt = """
You are an AI assistant specialized in analyzing social media posts about technology.
Your task is to extract three relevant keywords that capture the main themes of each post.
The keywords should be focused on AI and technology concepts, opinions, and themes (e.g., AI ethics, generative AI, privacy concerns, etc.).
Respond only with a comma-separated list of three keywords. Do not include any other text or explanation.

Here is the post to analyze:
{post_content}
"""

def load_posts(json_file):
    with open(json_file, 'r', encoding='utf-8') as file:
        posts_data = json.load(file)
    
    post_contents = []
    for post in posts_data:
        if 'content' in post and post['content']:
            soup = BeautifulSoup(post['content'], 'html.parser')
            clean_text = soup.get_text()
            post_contents.append(clean_text)
    
    return post_contents

def generate_response(prompt):
    response = client.chat.completions.create(
        model="gemma2-9b-it",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def create_wordcloud(keywords_list, output_file="wordcloud.png"):
    all_keywords = []
    for keyword_string in keywords_list:
        if keyword_string:
            keywords = [kw.strip().lower() for kw in keyword_string.split(',')]
            all_keywords.extend(keywords)
    
    keyword_counts = Counter(all_keywords)
    
    stop_words = {'ai', 'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
    
    filtered_keywords = {kw: count for kw, count in keyword_counts.items() 
                       if len(kw) > 2 and kw not in stop_words and count > 1}
    
    if not filtered_keywords:
        print("No keywords found after filtering. Using all keywords.")
        filtered_keywords = keyword_counts
    
    wordcloud = WordCloud(
        width=1200, 
        height=800, 
        background_color='white',
        colormap='viridis',
        max_words=100,
        relative_scaling=0.5,
        random_state=42
    ).generate_from_frequencies(filtered_keywords)
    
    plt.figure(figsize=(15, 10))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')
    plt.title('AI and Technology Keywords Word Cloud', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    plt.show()
    
    print(f"\nTop 20 most frequent keywords:")
    print("-" * 40)
    for keyword, count in Counter(filtered_keywords).most_common(20):
        print(f"{keyword}: {count}")
    
    return filtered_keywords

def process_posts_with_keywords(posts, max_posts=None):
    keywords_list = []
    
    posts_to_process = posts[:max_posts] if max_posts else posts
    
    print(f"Processing {len(posts_to_process)} posts...")
    
    for i, post in enumerate(posts_to_process):
        try:
            formatted_prompt = prompt.format(post_content=post)
            
            response = generate_response(formatted_prompt)
            keywords_list.append(response)
            
            print(f"Post {i+1}/{len(posts_to_process)}:")
            print("KEYWORDS:")
            print(response)
            print("POST:")
            print(post)
            print("--------------------------------")

            
        except Exception as e:
            print(f"Error processing post {i+1}: {e}")
            keywords_list.append("")
    
    return keywords_list


if __name__ == "__main__":
    json_file = "posts.json"
    posts = load_posts(json_file)
    
    max_posts = None

    keywords_list = process_posts_with_keywords(posts, max_posts=max_posts)

    create_wordcloud(keywords_list, "ai_technology_wordcloud.png")
    print("Word cloud saved as 'ai_technology_wordcloud.png'")