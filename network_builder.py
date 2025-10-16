import json
import networkx as nx

posts_json_file = "posts.json"
users_json_file = "users.json"

def create_information_diffusion_network(posts_data):
    G = nx.DiGraph()
    print("Creating Information Diffusion Network...")

    post_dict = {post["id"]: post for post in posts_data}

    for post_id, post in post_dict.items():
        content = post.get("content")
        url = post.get("url")
        node_attributes = {
            "type": "post",
            "content": content,
            "url": url
        }
        cleaned_attributes = {k: v for k, v in node_attributes.items() if v is not None}
        G.add_node(post_id, **cleaned_attributes)

        if post.get("in_reply_to_id"):
            parent_post_id = post["in_reply_to_id"]
            if parent_post_id in post_dict:
                G.add_edge(parent_post_id, post_id, relation="reply")

        reblogged_by_ids = post.get("reblogged_by_ids", [])
        for user_id in reblogged_by_ids:
            if user_id not in G:
                G.add_node(user_id, type="user")
            
            G.add_edge(user_id, post_id, relation="reblog")

        found_with_hashtags = post.get("found_with_hashtags", [])
        for hashtag in found_with_hashtags:
            if hashtag not in G:
                G.add_node(hashtag, type="hashtag")
            
            G.add_edge(hashtag, post_id, relation="hashtag")
    
    print(f"Information Diffusion Network created with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.")
    return G

def create_friendship_network(users_data):
    G = nx.Graph()
    print("Creating Friendship Network...")

    user_ids = set(users_data.keys()) 

    for user_id, user_data in users_data.items():
        profile = user_data.get('profile', {})
        cleaned_attributes = {
            'username': profile.get('username'),
            'acct': profile.get('acct'),
            'display_name': profile.get('display_name'),
            'followers_count': profile.get('followers_count'),
            'following_count': profile.get('following_count'),
            'statuses_count': profile.get('statuses_count'),
            'note': profile.get('note')
        }
        
        filtered_attributes = {k: v for k, v in cleaned_attributes.items() if v is not None}
        
        G.add_node(user_id, **filtered_attributes)
        
        if "followers_list" in user_data:
            for follower_id in user_data["followers_list"]:
                if follower_id in user_ids: 
                    G.add_edge(user_id, follower_id, relation="friendship")
        
        if "followees_list" in user_data:
            for followee_id in user_data["followees_list"]:
                if followee_id in user_ids:
                    G.add_edge(user_id, followee_id, relation="friendship")
    
    print(f"Friendship Network created with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.")
    return G

def save_network(G, filename):
    try:
        nx.write_gexf(G, filename)
        print(f"Network saved to {filename}")
    except Exception as e:
        print(f"Error saving network: {e}")

if __name__ == "__main__":
    try:
        with open(posts_json_file, "r") as f:
            posts = json.load(f)
        
        with open(users_json_file, "r") as f:
            users = json.load(f)

    except FileNotFoundError:
        print("One or both data files not found. Please ensure data collection is complete.")
        exit()

    info_net = create_information_diffusion_network(posts)
    info_net_file = "information_diffusion_network.gexf"
    save_network(info_net, info_net_file)

    friend_net = create_friendship_network(users)
    friend_net_file = "friendship_network.gexf"
    save_network(friend_net, friend_net_file)