from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]

def validate_post(post_data):
    if 'title' not in post_data or 'content' not in post_data:
        return False
    return True


def find_post_by_id(post_id):
    for post in POSTS:
        if post['id'] == post_id:
            return post
    return None


@app.route('/api/posts', methods=['GET', 'POST'])
def get_posts():
    if request.method == 'POST':
        new_post = request.get_json()
        if not validate_post(new_post):
            return jsonify({"error": "Invalid post data"}), 400
        new_id = max(post['id'] for post in POSTS) + 1
        new_post['id'] = new_id

        POSTS.append(new_post)

        return jsonify(new_post)

    else:
        return jsonify(POSTS)


@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete(id):
    post = find_post_by_id(id)
    if post is None:
        return 'Post not found', 404
    else:
        POSTS.remove(post)

    delete_answer = {'message':"Post with id <id> has been deleted successfully"}
    return jsonify(delete_answer)


@app.errorhandler(404)
def not_found_error(error):
    return jsonify({"error": "Not Found"}), 404


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
