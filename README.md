# iMessages Wrapped 📱

Your personal iMessage analytics - like Spotify Wrapped, but for your text messages! Get insights into your messaging habits, most active conversations, reactions, emojis, and more.

## Features

- **Chat Statistics**: See which chats have the most messages
- **Message Analytics**: Find out who sends the most messages
- **Reaction Analytics**: 
  - Who receives the most reactions
  - Who sends the most reactions
  - Messages sent to reactions received ratio
- **Hall of Fame**: Most reacted-to messages
- **Emoji Analysis**: Most frequently used emojis
- **Word Analysis**: Most common words (optional)

## Requirements

- Python 3.7+
- macOS (to access iMessage database)
- Required Python packages:
  - `pandas`
  - `emoji`

Install dependencies:
```bash
pip install pandas emoji
```

## Getting Your iMessage Data

The program reads from a SQLite database file (`chat.db`) that contains your iMessage history. Here's how to retrieve it:

### Step 1: Locate the iMessage Database

The iMessage database is stored at:
```
~/Library/Messages/chat.db
```

### Step 2: Copy the Database (Recommended)

**Important**: Always work with a copy of the database, never the original!

1. Open Terminal
2. Navigate to your project directory:
   ```bash
   cd "/path/to/iMessages Wrapped"
   ```
3. Copy the database:
   ```bash
   cp ~/Library/Messages/chat.db .
   ```

### Alternative: Create a Symlink (Advanced)

If you want to always use the latest data without copying:
```bash
ln -s ~/Library/Messages/chat.db chat.db
```

**Note**: The original database may be locked if Messages.app is running. You may need to:
- Close Messages.app temporarily, or
- Use a copy instead of a symlink

### Step 3: Verify the Database

Verify the file was copied correctly:
```bash
ls -lh chat.db
```

You should see a file (usually several hundred MB to a few GB depending on your message history).

## Setup

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install pandas emoji
   ```

3. **Copy your chat.db file** (see instructions above)

4. **Configure your chat ID and phone numbers**:
   
   Edit `vars.py` to set:
   - `UT_FRIENDS_AND_CO_ID`: The chat ID you want to analyze (see below for how to find it)
   - `phone_numbers`: Dictionary mapping phone numbers/emails to names

### Finding Your Chat ID

1. Run the program once with the `list_chats_with_display_names()` function uncommented
2. Look for your chat in the output and note its `ROWID`
3. Update `UT_FRIENDS_AND_CO_ID` in `vars.py` with that ROWID

Or query directly:
```bash
sqlite3 chat.db "SELECT ROWID, chat_identifier, display_name FROM chat WHERE display_name IS NOT NULL;"
```

## Configuration

Edit `vars.py` to customize:

```python
# The chat ID to analyze
UT_FRIENDS_AND_CO_ID = 357

# Map phone numbers/emails to display names
phone_numbers = {
    "+1234567890": "John Doe",
    "+0987654321": "Jane Smith",
    "email@example.com": "Email Contact",
    # ... add more mappings
}
```

## Usage

Run the program:
```bash
python main.py
```

The program will output various statistics about your selected chat:

- **Most Messages Sent**: Who sends the most messages
- **Most Reactions Received**: Who gets the most reactions
- **Messages to Reactions Ratio**: Efficiency metric (lower = more reactions per message)
- **Most Reactions Sent**: Who gives the most reactions
- **Hall of Fame**: Individual messages with the most reactions
- **Top Emojis Used**: Most frequently used emojis

## Example Output

```
============================================================
--- Most Messages Sent ---
============================================================
              sender  msg_count
0        Akshat Kumar       5234
1        Parth Gupta        3421
2        Aarush Kaboo       2890
...

============================================================
--- Most Reactions Received ---
============================================================
person_who_was_reacted_to  reaction_count
0              Akshat Kumar             892
1              Parth Gupta              567
...

============================================================
--- Messages Sent to Reactions Received Ratio ---
============================================================
            person  messages_sent  reactions_received     ratio
0    Akshat Kumar           5234                  892  5.87
1    Parth Gupta            3421                  567  6.03
...
```

**Enjoy your iMessages Wrapped!** 

