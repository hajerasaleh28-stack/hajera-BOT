import streamlit as st
from groq import Groq
from pypdf import PdfReader
from docx import Document
from database import (
    create_tables,
    save_conversation,
    save_message,
    load_conversations,
    delete_all_conversations,
)
from io import BytesIO
import base64
import uuid


# =====================================================
# 1. PAGE SETUP
# =====================================================

st.set_page_config(
    page_title="GroqChat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

create_tables()


# =====================================================
# 2. SESSION STATE
# =====================================================

if "conversations" not in st.session_state:
    saved_chats = load_conversations()

    if saved_chats:
        st.session_state.conversations = saved_chats
    else:
        first_id = str(uuid.uuid4())

        st.session_state.conversations = {
            first_id: {
                "title": "New Chat",
                "messages": []
            }
        }

        save_conversation(first_id, "New Chat")

if "current_chat" not in st.session_state:
    st.session_state.current_chat = list(
        st.session_state.conversations.keys()
    )[-1]


# =====================================================
# 3. THEME COLORS (PERMANENT JET BLACK & GREY)
# =====================================================

page_bg = "#0a0a0a"
card_bg = "#171717"
text_color = "#ffffff"
muted_color = "#a3a3a3"
border_color = "#3f3f46"
user_bg = "#262626"
sidebar_bg = "#050505"
sidebar_border = "#27272a"
sidebar_btn_bg = "#18181b"
sidebar_btn_hover = "#27272a"
toggle_arrow_color = "#ffffff"
toggle_arrow_frame = "#18181b"
toggle_arrow_border = "#52525b"


# =====================================================
# 4. CUSTOM CSS
# =====================================================

st.markdown(
    f"""
    <style>

    :root {{
        --page-bg: {page_bg};
        --card-bg: {card_bg};
        --text-color: {text_color};
        --muted-color: {muted_color};
        --border-color: {border_color};
        --user-bg: {user_bg};
        --sidebar-bg: {sidebar_bg};
        --sidebar-border: {sidebar_border};
        --sidebar-btn-bg: {sidebar_btn_bg};
        --sidebar-btn-hover: {sidebar_btn_hover};
        --toggle-arrow-color: {toggle_arrow_color};
        --toggle-arrow-frame: {toggle_arrow_frame};
        --toggle-arrow-border: {toggle_arrow_border};
    }}

    /* MAIN APPLICATION */

    .stApp {{
        background: var(--page-bg) !important;
        color: var(--text-color) !important;
    }}

    /* STREAMLIT HEADER */

    header[data-testid="stHeader"] {{
        display: flex !important;
        visibility: visible !important;
        opacity: 1 !important;
        background: transparent !important;
        z-index: 999999 !important;
    }}

    /* SIDEBAR TOGGLE ARROWS */

    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebarCollapsedControl"] {{
        visibility: visible !important;
        opacity: 1 !important;
        color: var(--toggle-arrow-color) !important;
        z-index: 999999 !important;
    }}

    [data-testid="stSidebarCollapseButton"] button,
    [data-testid="stSidebarCollapsedControl"] button {{
        color: var(--toggle-arrow-color) !important;
        background-color: var(--toggle-arrow-frame) !important;
        border: 1.5px solid var(--toggle-arrow-border) !important;
        border-radius: 8px !important;
        opacity: 1 !important;
    }}

    [data-testid="stSidebarCollapseButton"] svg,
    [data-testid="stSidebarCollapsedControl"] svg,
    [data-testid="stSidebarCollapseButton"] svg *,
    [data-testid="stSidebarCollapsedControl"] svg * {{
        color: #ffffff !important;
        fill: #ffffff !important;
        stroke: #ffffff !important;
        opacity: 1 !important;
    }}

    #MainMenu,
    footer {{
        visibility: hidden !important;
    }}

    /* SIDEBAR BACKGROUND */

    section[data-testid="stSidebar"] {{
        background-color: var(--sidebar-bg) !important;
        border-right: 1px solid var(--sidebar-border) !important;
    }}

    section[data-testid="stSidebar"] > div {{
        background-color: var(--sidebar-bg) !important;
        padding: 22px 16px !important;
    }}

    /* SIDEBAR TEXT */

    section[data-testid="stSidebar"],
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {{
        color: #f4f4f5 !important;
    }}

    /* BRAND */

    .brand {{
        display: flex;
        align-items: center;
        gap: 10px;
        color: #ffffff;
        font-family: Georgia, serif;
        font-size: 27px;
        font-weight: 700;
    }}

    .brand-mark {{
        color: #d4d4d8;
        font-size: 30px;
    }}

    .brand-tagline {{
        color: #a1a1aa;
        font-size: 12px;
        margin: 0 0 22px 45px;
    }}

    .side-label {{
        color: #a1a1aa;
        font-size: 11px;
        letter-spacing: 1.2px;
        font-weight: 700;
        margin: 22px 6px 10px;
    }}

    /* MAIN AREA */

    .block-container {{
        max-width: 1120px;
        padding-top: 30px;
        padding-bottom: 110px;
    }}

    /* WELCOME SCREEN */

    .welcome-wrap {{
        text-align: center;
        padding: 48px 0 20px;
    }}

    .robot {{
        font-size: 82px;
        line-height: 1.2;
        filter: grayscale(100%) contrast(1.15);
    }}

    .welcome-title {{
        color: var(--text-color);
        font-family: Georgia, serif;
        font-size: clamp(38px, 5vw, 60px);
        font-weight: 700;
        margin: 10px 0;
    }}

    .welcome-subtitle {{
        color: var(--text-color);
        font-family: Georgia, serif;
        font-size: clamp(21px, 3vw, 30px);
    }}

    .welcome-note {{
        color: var(--muted-color);
        font-size: 14px;
        margin-top: 12px;
    }}

    .suggestion-caption {{
        color: var(--muted-color);
        font-size: 11px;
        letter-spacing: 1.1px;
        text-align: center;
        margin: 20px 0 12px;
    }}

    /* PREVENT STRAY CODE BLOCKS FROM RENDERING AS DARK BOXES */

    [data-testid="stMarkdownContainer"] pre,
    [data-testid="stMarkdownContainer"] code {{
        white-space: pre-wrap !important;
    }}

    /* GENERAL BUTTONS */

    .stButton button {{
        border: 1px solid var(--border-color) !important;
        border-radius: 15px !important;
        background-color: var(--card-bg) !important;
        color: var(--text-color) !important;
        min-height: 65px;
        white-space: normal !important;
        box-shadow: none !important;
        transition: none !important;
    }}

    .stButton button p {{
        color: var(--text-color) !important;
    }}

    .stButton button:hover {{
        background-color: var(--user-bg) !important;
        border-color: var(--text-color) !important;
    }}

    /* SIDEBAR BUTTONS */

    section[data-testid="stSidebar"]
    div[data-testid="stButton"] button,
    section[data-testid="stSidebar"] button[kind="primary"],
    section[data-testid="stSidebar"]
    button[data-testid="baseButton-primary"] {{
        background: var(--sidebar-btn-bg) !important;
        background-color: var(--sidebar-btn-bg) !important;
        background-image: none !important;
        color: #ffffff !important;
        border: 1px solid #3f3f46 !important;
        border-radius: 13px !important;
        box-shadow: none !important;
        text-align: left !important;
    }}

    section[data-testid="stSidebar"]
    div[data-testid="stButton"] button p,
    section[data-testid="stSidebar"]
    button[kind="primary"] p {{
        color: #ffffff !important;
    }}

    section[data-testid="stSidebar"]
    div[data-testid="stButton"] button:hover,
    section[data-testid="stSidebar"]
    button[kind="primary"]:hover {{
        background: var(--sidebar-btn-hover) !important;
        background-color: var(--sidebar-btn-hover) !important;
        background-image: none !important;
        color: #ffffff !important;
        border-color: #d4d4d8 !important;
    }}

    /* CHAT MESSAGES */

    [data-testid="stChatMessage"] {{
        background: var(--card-bg) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 17px !important;
        padding: 15px !important;
        margin: 12px 0 !important;
        color: var(--text-color) !important;
    }}

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li {{
        color: var(--text-color) !important;
    }}

    /* CHAT INPUT OUTER BACKGROUND */

    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"],
    .stChatFloatingInputContainer {{
        background: transparent !important;
        box-shadow: none !important;
    }}

    /* CHAT INPUT BOX (BLACK BACKGROUND + WHITE TEXT) */

    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] > div > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {{
        background: #050505 !important;
        background-color: #050505 !important;
        color: #ffffff !important;
        border-color: #3f3f46 !important;
        border-radius: 24px !important;
    }}

    [data-testid="stChatInput"] textarea {{
        background: #050505 !important;
        background-color: #050505 !important;
        color: #ffffff !important;
        caret-color: #ffffff !important;
    }}

    [data-testid="stChatInput"] textarea::placeholder {{
        color: #e4e4e7 !important;
        opacity: 1 !important;
    }}

    [data-testid="stChatInput"] button,
    [data-testid="stChatInput"] svg {{
        color: #ffffff !important;
        fill: #ffffff !important;
    }}

    .chat-heading {{
        color: var(--text-color);
        font-family: Georgia, serif;
        font-size: 24px;
        font-weight: 700;
        margin-bottom: 20px;
    }}

    /* MOBILE RESPONSIVE DESIGN */

    @media screen and (max-width: 768px) {{

        .block-container {{
            padding: 12px 12px 100px !important;
            max-width: 100% !important;
        }}

        .welcome-wrap {{
            padding: 25px 5px 12px !important;
        }}

        .robot {{
            font-size: 55px !important;
        }}

        .welcome-title {{
            font-size: 34px !important;
        }}

        .welcome-subtitle {{
            font-size: 21px !important;
        }}

        .welcome-note {{
            font-size: 12px !important;
            line-height: 1.5;
        }}

        .suggestion-caption {{
            font-size: 10px !important;
            margin-top: 15px !important;
        }}

        .stButton button {{
            min-height: 52px !important;
            padding: 7px !important;
            font-size: 12px !important;
        }}

        .chat-heading {{
            font-size: 20px !important;
        }}

        [data-testid="stChatMessage"] {{
            padding: 11px !important;
            margin: 8px 0 !important;
        }}

        section[data-testid="stSidebar"] {{
            width: min(300px, 85vw) !important;
            min-width: min(300px, 85vw) !important;
        }}

    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# 5. GROQ CONNECTION
# =====================================================

client = Groq(
    api_key=st.secrets["GROQ_API_KEY"]
)

TEXT_MODEL = "openai/gpt-oss-120b"
VISION_MODEL = "qwen/qwen3.8-27b"


# =====================================================
# 6. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown(
        '<div class="brand"><span class="brand-mark">✦</span>GroqChat</div>'
        '<div class="brand-tagline">Smart. Fast. Helpful.</div>',
        unsafe_allow_html=True,
    )

    if st.button(
        "＋  New Chat",
        type="primary",
        use_container_width=True,
        key="new_chat"
    ):

        new_id = str(uuid.uuid4())

        st.session_state.conversations[new_id] = {
            "title": "New Chat",
            "messages": []
        }

        save_conversation(new_id, "New Chat")
        st.session_state.current_chat = new_id

        st.rerun()

    st.markdown(
        '<div class="side-label">CHAT HISTORY</div>',
        unsafe_allow_html=True
    )

    for chat_id, chat in reversed(
        list(st.session_state.conversations.items())
    ):

        title = chat.get("title", "New Chat")

        if st.button(
            "▤  " + title[:27],
            type="primary",
            key=f"history_{chat_id}",
            use_container_width=True
        ):

            st.session_state.current_chat = chat_id
            st.rerun()

    st.divider()

    if st.button(
        "Clear all chats",
        type="primary",
        use_container_width=True,
        key="clear_all"
    ):

        delete_all_conversations()

        new_id = str(uuid.uuid4())

        st.session_state.conversations = {
            new_id: {
                "title": "New Chat",
                "messages": []
            }
        }

        save_conversation(new_id, "New Chat")
        st.session_state.current_chat = new_id

        st.rerun()


# =====================================================
# 7. CURRENT CONVERSATION
# =====================================================

current_id = st.session_state.current_chat
current_chat = st.session_state.conversations[current_id]
messages = current_chat["messages"]


# =====================================================
# 8. DOCUMENT READER
# =====================================================

def read_document(uploaded_file):

    filename = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if filename.endswith(".pdf"):

        pdf = PdfReader(BytesIO(file_bytes))

        return "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        )

    elif filename.endswith(".docx"):

        document = Document(BytesIO(file_bytes))

        return "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
        )

    elif filename.endswith(".txt"):

        return file_bytes.decode(
            "utf-8",
            errors="replace"
        )

    return ""


# =====================================================
# 9. WELCOME SCREEN AND CHAT HISTORY
# =====================================================

if not messages:

    welcome_html = (
        '<div class="welcome-wrap">'
        '<div class="robot">🤖</div>'
        '<div class="welcome-title">Hello there! ♡</div>'
        '<div class="welcome-subtitle">How can I help you today?</div>'
        '<div class="welcome-note">Ask anything, learn something new, or bring a file to explore.</div>'
        '</div>'
        '<div class="suggestion-caption">A LITTLE INSPIRATION TO GET STARTED</div>'
    )

    st.markdown(
        welcome_html,
        unsafe_allow_html=True
    )

    suggestions = [
        (
            "💡 Explain a concept",
            "Explain a difficult concept in simple words with an example."
        ),
        (
            "〈/〉 Help with coding",
            "Help me understand a coding concept with a practical example."
        ),
        (
            "🎓 Study with me",
            "Help me create a simple study plan for my exams."
        ),
        (
            "🚀 Generate ideas",
            "Suggest some creative and practical project ideas for students."
        )
    ]

    columns = st.columns(4)

    for column, (label, question) in zip(
        columns,
        suggestions
    ):

        with column:

            if st.button(
                label,
                key=f"suggestion_{label}",
                use_container_width=True
            ):

                st.session_state.suggested_prompt = question
                st.rerun()

else:

    st.markdown(
        '<div class="chat-heading">Your conversation</div>',
        unsafe_allow_html=True
    )

    for message in messages:

        avatar = (
            "🤖"
            if message["role"] == "assistant"
            else "👤"
        )

        with st.chat_message(
            message["role"],
            avatar=avatar
        ):

            st.markdown(message["content"])


# =====================================================
# 10. CHAT INPUT
# =====================================================

prompt = st.chat_input(
    "Message GroqChat...",
    accept_file="multiple",
    file_type=[
        "pdf",
        "docx",
        "txt",
        "png",
        "jpg",
        "jpeg",
        "webp"
    ],
    max_upload_size=20
)

suggested_prompt = st.session_state.pop(
    "suggested_prompt",
    None
)


# =====================================================
# 11. PROCESS USER INPUT
# =====================================================

if prompt or suggested_prompt:

    user_text = (
        prompt.text.strip()
        if prompt
        else suggested_prompt
    )

    uploaded_files = (
        prompt.files
        if prompt
        else []
    )

    document_context = ""
    image_parts = []
    file_names = []

    for uploaded_file in uploaded_files:

        filename = uploaded_file.name
        file_names.append(filename)

        if filename.lower().endswith(
            (".pdf", ".docx", ".txt")
        ):

            try:

                extracted_text = read_document(
                    uploaded_file
                )

                document_context += (
                    f"\n\nDocument: {filename}\n"
                    f"{extracted_text[:30000]}"
                )

            except Exception as error:

                st.error(
                    f"Could not read {filename}: {error}"
                )

        elif filename.lower().endswith(
            (".png", ".jpg", ".jpeg", ".webp")
        ):

            if len(image_parts) < 3:

                encoded_image = base64.b64encode(
                    uploaded_file.getvalue()
                ).decode("utf-8")

                extension = filename.rsplit(
                    ".",
                    1
                )[-1].lower()

                mime_type = (
                    "jpeg"
                    if extension == "jpg"
                    else extension
                )

                image_parts.append(
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                f"data:image/{mime_type};base64,"
                                f"{encoded_image}"
                            )
                        }
                    }
                )

    if not user_text:

        user_text = "Please analyze the uploaded file(s)."

    if file_names:

        user_text += (
            "\n\nAttached: "
            + ", ".join(file_names)
        )

    # SAVE CONVERSATION TITLE

    if not messages:

        current_chat["title"] = (
            user_text[:30].replace("\n", " ")
        )

        save_conversation(
            current_id,
            current_chat["title"]
        )

    # DISPLAY USER MESSAGE

    with st.chat_message(
        "user",
        avatar="👤"
    ):

        st.markdown(user_text)

    # SAVE USER MESSAGE

    messages.append(
        {
            "role": "user",
            "content": user_text
        }
    )

    save_message(
        current_id,
        "user",
        user_text
    )

    full_user_text = user_text

    if document_context:

        full_user_text += (
            "\n\nDocument content:\n"
            + document_context
        )

    # =================================================
    # 12. GROQ RESPONSE
    # =================================================

    with st.chat_message(
        "assistant",
        avatar="🤖"
    ):

        with st.spinner("Thinking..."):

            try:

                api_messages = [
                    {
                        "role": message["role"],
                        "content": message["content"]
                    }
                    for message in messages[:-1]
                ]

                if image_parts:

                    vision_content = [
                        {
                            "type": "text",
                            "text": full_user_text
                        }
                    ] + image_parts

                    api_messages.append(
                        {
                            "role": "user",
                            "content": vision_content
                        }
                    )

                    selected_model = VISION_MODEL

                else:

                    api_messages.append(
                        {
                            "role": "user",
                            "content": full_user_text
                        }
                    )

                    selected_model = TEXT_MODEL

                response = client.chat.completions.create(
                    model=selected_model,
                    messages=api_messages,
                    temperature=0.7,
                    max_completion_tokens=2048
                )

                assistant_reply = (
                    response.choices[0].message.content
                )

                if not assistant_reply:

                    assistant_reply = (
                        "I couldn't generate a response. "
                        "Please try again."
                    )

                st.markdown(assistant_reply)

                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_reply
                    }
                )

                save_message(
                    current_id,
                    "assistant",
                    assistant_reply
                )

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )

                error_message = (
                    "Sorry, something went wrong. "
                    "Please try again."
                )

                messages.append(
                    {
                        "role": "assistant",
                        "content": error_message
                    }
                )

                save_message(
                    current_id,
                    "assistant",
                    error_message
                )