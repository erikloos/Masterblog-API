"""Module to handle the backend for the post application."""

from flask import Flask, jsonify, request, abort
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.config['JSON_SORT_KEYS'] = False

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]

ALLOWED_CATEGORIES = ["title", "content"]
ALLOWED_DIRECTIONS = ["asc", "desc"]


def validate_post(post_data):
    """Validates the request body for creating a new post."""
    if 'title' not in post_data:
        return "Invalid request: 'title' is missing"
    if 'content' not in post_data:
        return "Invalid request: 'content' is missing"
    return None


def validate_sort_params(sort_category, sort_direction):
    """Validates sorting parameter."""
    if sort_category not in ALLOWED_CATEGORIES:
        return "Invalid category! Allowed categories are: title, content"
    if sort_direction not in ALLOWED_DIRECTIONS:
        return "Invalid direction! Allowed directions are: asc, desc"
    return None


def find_post_by_id(post_id):
    """Find a post by its id or return None if no Post was found."""
    for post in POSTS:
        if post['id'] == post_id:
            return post
    return None


@app.route('/api/posts', methods=['GET', 'POST'])
def get_posts():
    """
    List and creates posts.
     Get:
     - Return all posts.
     - Sorts the posts if the given parameter are given.
     Post:
     - Create a new post
     - Needs a JSON body with 'title' and 'content'.
     """

    if request.method == 'POST':
        data = request.get_json()
        if not request.is_json or data is None:
            return jsonify({"error": "Invalid request body"}), 400
        bad_request = validate_post(data)
        if bad_request:
            return jsonify({"error": bad_request}), 400
        if not POSTS:
            new_id = 1
        else:
            new_id = max(post['id'] for post in POSTS) + 1
        new_post = {
                    'id': new_id,
                    'title': data['title'],
                    'content': data['content']
                    }
        POSTS.append(new_post)
        return jsonify(new_post), 201

    else:
        sort_category = request.args.get("sort")
        sort_direction = request.args.get("direction")
        if sort_category or sort_direction:
            sort_error = validate_sort_params(sort_category, sort_direction)
            if sort_error:
                return jsonify({"error": sort_error}), 400
            if sort_direction == 'asc':
                sorted_list =  sorted(POSTS, key=lambda post: post[sort_category])
                return jsonify(sorted_list)
            else:
                sorted_list =  sorted(POSTS, key=lambda post: post[sort_category], reverse=True)
                return jsonify(sorted_list)
        else:
            return jsonify(POSTS)


@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete(post_id):
    """Delete a post by its id."""
    post = find_post_by_id(post_id)
    if post is None:
        abort(404)
    else:
        POSTS.remove(post)

    return jsonify({'message': f"Post with id {post_id} has been deleted successfully."})


@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update(post_id):
    """
    Update a post by its id.
    Need a JSON body with optional argument 'title' and 'content'.
    """
    post = find_post_by_id(post_id)
    if post is None:
        abort(404)
    data = request.get_json()
    if 'title' in data:
        post['title'] = data['title']
    if 'content' in data:
        post['content'] = data['content']

    return jsonify(post), 200


@app.route('/api/posts/search', methods=['GET'])
def search():
    """
    Searches posts by title and/or content
    Query parameters:
    'title' (str, optional)
    'content' (str, optional)
    """
    filtered_posts = []
    search_title = request.args.get('title')
    search_content = request.args.get('content')
    if search_title and search_content:
        filtered_posts = [post for post in POSTS
                          if search_title.lower()
                          in str(post['title']).lower()
                          and search_content.lower() in str(post['content']).lower()]
    elif search_title:
        filtered_posts = [post for post in POSTS
                          if search_title.lower()
                          in str(post['title']).lower()]
    elif search_content:
        filtered_posts = [post for post in POSTS
                          if search_content.lower()
                          in str(post['content']).lower()]

    return jsonify(filtered_posts)


@app.errorhandler(404)
def not_found_error(error):
    """Handles 404 Error"""
    return jsonify({"error": "Post not Found"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """Handles 405 Error"""
    return jsonify({"error": "Method not allowed"}), 405


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
