import zulip

client = zulip.Client(config_file="./zuliprc")

def send_message(content, topic="website status", stream_id=15):
    """
    Sends a message to a Zulip stream/topic using the bot credentials.
    
    Args:
        content (str): Markdown content to send
        topic (str): Topic name (default: "website status")
        stream_id (int): Stream ID (default: 15)
    """
    request = {
        "type": "stream",
        "to": stream_id,
        "topic": topic,
        "content": content,
    }
    try:
        pass
#        result = client.send_message(request)
#        return result
    except Exception as e:
        print("Error sending Zulip message:", e)
        return None

