import sqlite3
import pandas as pd
from vars import *
import emoji
from collections import Counter
import re

def get_most_common_words(conn, chat_id, limit=50):
    """
    Finds the most frequently used words, excluding common 'stop words'.
    """
    # 1. Get all text messages
    query = """
    SELECT text
    FROM message m
    JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
    WHERE cmj.chat_id = ?
    AND m.text IS NOT NULL
    AND m.associated_message_type = 0
    """
    df = pd.read_sql_query(query, conn, params=(chat_id,))

    # 2. Define Stop Words (Common words to ignore)
    # You can expand this list or use a library like NLTK if you want more precision.
    stop_words = {
        'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 
        'for', 'not', 'on', 'with', 'he', 'as', 'you', 'do', 'at', 'this', 
        'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her', 'she', 'or', 
        'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what', 
        'so', 'up', 'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me',
        'like', 'im', 'just', 'can', 'know', 'dont', 'is', 'are', 'was', 'were',
        'its', 'got', 'has', 'had', 'u', 'ur', 'ok', 'yeah', 'lol', 'good',
        'too', 'really', 'did', 'want', 'cant', 'right', 'going', 'think'
    }

    all_words = []

    # 3. Process text
    for text in df['text']:
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs (http/https)
        text = re.sub(r'http\S+', '', text)
        
        # Replace punctuation with spaces (keeps words intact)
        text = re.sub(r'[^\w\s]', ' ', text)
        
        # Split by whitespace to get words
        words = text.split()
        
        for word in words:
            # Filter out stop words and single characters (optional)
            if word not in stop_words and len(word) > 1:
                all_words.append(word)

    # 4. Count and DataFrame
    word_counts = Counter(all_words)
    results = pd.DataFrame(word_counts.most_common(limit), columns=['Word', 'Count'])
    
    return results

def list_chats_by_message_count(conn):
    """
    Lists all chats sorted by the number of messages in descending order.
    
    Args:
        conn: SQLite database connection
    
    Returns:
        pandas.DataFrame: DataFrame with chat information and message counts
    """
    query = """
    SELECT 
        c.ROWID as chat_id,
        c.chat_identifier,
        c.display_name,
        COUNT(cmj.message_id) as message_count
    FROM chat c
    LEFT JOIN chat_message_join cmj ON c.ROWID = cmj.chat_id
    GROUP BY c.ROWID, c.chat_identifier, c.display_name
    ORDER BY message_count DESC
    """
    df = pd.read_sql_query(query, conn)
    return df

def list_chats_with_display_names(conn):
    """
    Lists all chats that have display names (useful for finding group chats).
    
    Args:
        conn: SQLite database connection
    
    Returns:
        pandas.DataFrame: DataFrame with chat ROWID, chat_identifier, and display_name
    """
    query = "SELECT ROWID, chat_identifier, display_name FROM chat WHERE display_name IS NOT NULL"
    df = pd.read_sql_query(query, conn)
    return df

def get_most_messages_sent(conn, chat_id):
    """
    Gets the count of messages sent by each person in a specific chat.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
    
    Returns:
        pandas.DataFrame: DataFrame with sender and msg_count, sorted by msg_count DESC
    """
    query = """
    SELECT 
        CASE 
            WHEN m.is_from_me = 1 THEN 'Akshat Kumar'
            ELSE h.id 
        END as sender,
        COUNT(*) as msg_count
    FROM message m
    LEFT JOIN handle h ON m.handle_id = h.ROWID
    JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
    WHERE cmj.chat_id = ?
        AND m.associated_message_type = 0
    GROUP BY sender
    ORDER BY msg_count DESC
    """
    df = pd.read_sql_query(query, conn, params=(chat_id,))
    return df

def get_most_reactions_received(conn, chat_id):
    """
    Gets the count of reactions received by each person in a specific chat.
    Reactions have an 'associated_message_type' between 2000-3000.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
    
    Returns:
        pandas.DataFrame: DataFrame with person_who_was_reacted_to and reaction_count, sorted by reaction_count DESC
    """
    query = """
    SELECT 
        CASE 
            WHEN original_msg.is_from_me = 1 THEN 'Akshat Kumar'
            ELSE h_original.id 
        END as person_who_was_reacted_to,
        COUNT(*) as reaction_count
    FROM message reaction_msg
    JOIN chat_message_join cmj_reaction ON reaction_msg.ROWID = cmj_reaction.message_id
    JOIN message original_msg ON SUBSTR(reaction_msg.associated_message_guid, INSTR(reaction_msg.associated_message_guid, '/') + 1) = original_msg.guid
    LEFT JOIN handle h_original ON original_msg.handle_id = h_original.ROWID
    JOIN chat_message_join cmj_original ON original_msg.ROWID = cmj_original.message_id
    WHERE cmj_reaction.chat_id = ?
    AND cmj_original.chat_id = ?
    AND reaction_msg.associated_message_type >= 2000
    GROUP BY person_who_was_reacted_to
    ORDER BY reaction_count DESC
    """
    df = pd.read_sql_query(query, conn, params=(chat_id, chat_id))
    return df

def get_most_reactions_sent(conn, chat_id):
    """
    Gets the count of reactions sent by each person in a specific chat.
    Reactions have an 'associated_message_type' between 2000-3000.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
    
    Returns:
        pandas.DataFrame: DataFrame with person_who_sent_reaction and reaction_count, sorted by reaction_count DESC
    """
    query = """
    SELECT 
        CASE 
            WHEN reaction_msg.is_from_me = 1 THEN 'Akshat Kumar'
            ELSE h_reaction.id 
        END as person_who_sent_reaction,
        COUNT(*) as reaction_count
    FROM message reaction_msg
    JOIN chat_message_join cmj ON reaction_msg.ROWID = cmj.message_id
    LEFT JOIN handle h_reaction ON reaction_msg.handle_id = h_reaction.ROWID
    WHERE cmj.chat_id = ?
    AND reaction_msg.associated_message_type >= 2000
    GROUP BY person_who_sent_reaction
    ORDER BY reaction_count DESC
    """
    df = pd.read_sql_query(query, conn, params=(chat_id,))
    return df

def get_most_reacted_messages(conn, chat_id, limit=10):
    """
    Finds the individual messages that received the most reactions in a specific chat.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
        limit: Number of top messages to return
    
    Returns:
        pandas.DataFrame: Top messages with sender, text, and reaction count
    """
    query = """
    SELECT 
        CASE 
            WHEN m_original.is_from_me = 1 THEN 'Akshat Kumar'
            ELSE h.id 
        END as sender,
        m_original.text as message_content,
        COUNT(m_reaction.ROWID) as reaction_count,
        datetime(m_original.date / 1000000000 + 978307200, 'unixepoch', 'localtime') as date_sent
    FROM message m_reaction
    JOIN chat_message_join cmj ON m_reaction.ROWID = cmj.message_id
    -- Join to find the original message using the GUID (stripping the prefix)
    JOIN message m_original ON SUBSTR(m_reaction.associated_message_guid, INSTR(m_reaction.associated_message_guid, '/') + 1) = m_original.guid
    LEFT JOIN handle h ON m_original.handle_id = h.ROWID
    WHERE cmj.chat_id = ?
        AND m_reaction.associated_message_type >= 2000 
        AND m_reaction.associated_message_type < 3000
    GROUP BY m_original.ROWID
    ORDER BY reaction_count DESC
    LIMIT ?
    """
    
    df = pd.read_sql_query(query, conn, params=(chat_id, limit))
    return df

def get_messages_to_reactions_ratio(conn, chat_id, phone_numbers_dict):
    """
    Calculates the ratio of messages sent to reactions received for each person.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
        phone_numbers_dict: Dictionary mapping phone numbers to names
    
    Returns:
        pandas.DataFrame: DataFrame with person, messages_sent, reactions_received, and ratio
    """
    # Get messages sent
    messages_sent = get_most_messages_sent(conn, chat_id)
    messages_sent['sender'] = messages_sent['sender'].replace(phone_numbers_dict)
    messages_sent = messages_sent.rename(columns={'sender': 'person', 'msg_count': 'messages_sent'})
    
    # Get reactions received
    reactions_received = get_most_reactions_received(conn, chat_id)
    reactions_received['person_who_was_reacted_to'] = reactions_received['person_who_was_reacted_to'].replace(phone_numbers_dict)
    reactions_received = reactions_received.rename(columns={'person_who_was_reacted_to': 'person', 'reaction_count': 'reactions_received'})
    
    # Merge the dataframes
    ratio_df = pd.merge(messages_sent, reactions_received, on='person', how='outer')
    
    # Fill NaN values with 0
    ratio_df['messages_sent'] = ratio_df['messages_sent'].fillna(0).astype(int)
    ratio_df['reactions_received'] = ratio_df['reactions_received'].fillna(0).astype(int)
    
    # Calculate ratio (messages sent per reaction received)
    # Avoid division by zero
    ratio_df['ratio'] = ratio_df.apply(
        lambda row: row['messages_sent'] / row['reactions_received'] if row['reactions_received'] > 0 else float('inf'),
        axis=1
    )
    
    # Sort by ratio (ascending - lower ratio means more reactions per message)
    ratio_df = ratio_df.sort_values('ratio', ascending=True)
    
    return ratio_df[['person', 'messages_sent', 'reactions_received', 'ratio']]

def get_most_common_emojis(conn, chat_id, limit=20):
    """
    Finds the most frequently used emojis in a specific chat.
    
    Args:
        conn: SQLite database connection
        chat_id: The ROWID of the chat to analyze
        limit: Number of top emojis to return
    
    Returns:
        pandas.DataFrame: DataFrame with Emoji, Count, and Description
    """
    # 1. Get all message text from the chat
    # We filter out NULL text and reaction messages (associated_message_type=0 is regular text)
    query = """
    SELECT text
    FROM message m
    JOIN chat_message_join cmj ON m.ROWID = cmj.message_id
    WHERE cmj.chat_id = ?
    AND m.text IS NOT NULL
    AND m.associated_message_type = 0
    """
    
    df = pd.read_sql_query(query, conn, params=(chat_id,))
    
    # 2. Iterate through messages and collect emojis
    all_emojis = []
    
    for text in df['text']:
        # emoji.emoji_list returns a list of dicts: [{'emoji': '😂', 'match_start': 0, ...}, ...]
        found = emoji.emoji_list(text)
        for item in found:
            all_emojis.append(item['emoji'])
            
    # 3. Count frequencies
    emoji_counts = Counter(all_emojis)
    
    # 4. Convert to DataFrame
    results = pd.DataFrame(emoji_counts.most_common(limit), columns=['Emoji', 'Count'])
    
    # Optional: Add text description of emoji (e.g., 'face with tears of joy')
    results['Description'] = results['Emoji'].apply(lambda x: emoji.demojize(x).replace(':', ''))
    
    return results

def main():
    """
    Main function that calls all query functions and displays the results.
    """
    # Connect to the copied database
    conn = sqlite3.connect('chat.db')

    
    # chat_id = UT_FRIENDS_AND_CO_ID
    chat_id = 491
    
    try:
        # # 1. List chats by message count
        # print("\n" + "="*60)
        # print("--- Chats by Message Count ---")
        # print("="*60)
        # chats_by_messages = list_chats_by_message_count(conn)
        # print(chats_by_messages)
        
        # # 2. List chats with display names (for finding group chats)
        # print("\n" + "="*60)
        # print("--- Chats with Display Names ---")
        # print("="*60)
        # chats_with_names = list_chats_with_display_names(conn)
        # print(chats_with_names)
        
        # Most messages sent in target chat
        print("\n" + "="*60)
        print(f"--- Most Messages Sent ---")
        print("="*60)
        most_messages = get_most_messages_sent(conn, chat_id)
        # Replace phone numbers with names
        most_messages['sender'] = most_messages['sender'].replace(phone_numbers)
        print(most_messages)
        
        # 4. Most reactions received in target chat
        print("\n" + "="*60)
        print(f"--- Most Reactions Received ---")
        print("="*60)
        most_reactions = get_most_reactions_received(conn, chat_id)
        # Replace phone numbers with names
        most_reactions['person_who_was_reacted_to'] = most_reactions['person_who_was_reacted_to'].replace(phone_numbers)
        print(most_reactions)
        
        # 5. Messages sent to reactions received ratio
        print("\n" + "="*60)
        print(f"--- Messages Sent to Reactions Received Ratio ---")
        print("="*60)
        ratio_df = get_messages_to_reactions_ratio(conn, chat_id, phone_numbers)
        print(ratio_df)

        # Most reacted to messages
        print("\n" + "="*60)
        print(f"--- Hall of Fame: Most Reacted Messages ---")
        print("="*60)
        top_messages = get_most_reacted_messages(conn, chat_id)
        top_messages['sender'] = top_messages['sender'].replace(phone_numbers)
        print(top_messages[['sender', 'reaction_count', 'message_content', 'date_sent']])

        # Most reactions sent
        print("\n" + "="*60)
        print(f"--- Most Reactions Sent ---")
        print("="*60)
        most_reactions_sent = get_most_reactions_sent(conn, chat_id)
        # Replace phone numbers with names
        most_reactions_sent['person_who_sent_reaction'] = most_reactions_sent['person_who_sent_reaction'].replace(phone_numbers)
        print(most_reactions_sent)

        # Most common emojis used
        print("\n" + "="*60)
        print(f"--- Top Emojis Used ---")
        print("="*60)
        top_emojis = get_most_common_emojis(conn, chat_id)
        print(top_emojis)

        # Most common words used
        # print("\n" + "="*60)
        # print(f"--- Top Words Used ---")
        # print("="*60)
        # top_words = get_most_common_words(conn, chat_id)
        # print(top_words)
        
    finally:
        conn.close()

if __name__ == "__main__":
    main()
