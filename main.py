import discord
import re
from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode

# --- CONFIGURATION ---
TOKEN = 'YOUR_BOT_TOKEN_HERE'

# List of "junk" tracking parameters to remove
# These are the same ones used by linkcleaner.app and ClearURLs
TRACKING_PARAMS = {
    'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', # Google/Standard UTMs
    'si', 'igsh', 'fbclid', 'gclid', 'msclkid', 'mc_cid', 'mc_eid',        # Platform specific (YT, IG, FB, etc)
    'ref', 'ref_', 'pf_rd_p', 'pf_rd_r', 'tag'                           # Amazon / Misc
}

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

def clean_url(url):
    parsed = urlparse(url)
    # Get the query parameters as a list of (key, value)
    query_params = parse_qsl(parsed.query)
    
    # Filter out any keys that are in our "junk" list
    cleaned_params = [(k, v) for k, v in query_params if k.lower() not in TRACKING_PARAMS]
    
    # Rebuild the URL
    new_query = urlencode(cleaned_params)
    cleaned_url = urlunparse((
        parsed.scheme,
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment
    ))
    return cleaned_url

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')

@client.event
async def on_message(message):
    # Don't let the bot respond to itself
    if message.author == client.user:
        return

    # Regex to find URLs in the message
    url_pattern = r'(https?://[^\s]+)'
    urls = re.findall(url_pattern, message.content)

    cleaned_links = []
    for url in urls:
        clean = clean_url(url)
        # Only add to list if the URL actually changed (meaning we removed junk)
        if clean != url:
            cleaned_links.append(clean)

    if cleaned_links:
        # Construct the response
        response = "**Cleaned Link(s):**\n" + "\n".join(cleaned_links)
        
        # Suggest the clean link by replying
        await message.reply(response, mention_author=False)
        
        # OPTIONAL: You can suppress the original message's embed to clean up the chat
        # await message.edit(suppress=True)

client.run(TOKEN)