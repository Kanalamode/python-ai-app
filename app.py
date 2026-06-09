import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---- Gemini ----

def stream_generate(prompt: str, model_name: str):
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt, stream=True)
        for chunk in response:
            try:
                if chunk.text:
                    yield chunk.text
            except Exception:
                pass
    except Exception as e:
        yield f"\n\n⚠️ エラーが発生しました: {str(e)}"


def check_api() -> bool:
    if not st.session_state.get("api_configured"):
        st.error("⚠️ サイドバーで Gemini API キーを設定してください。")
        return False
    return True


def copy_expander(text: str):
    with st.expander("テキストをコピー"):
        st.code(text, language=None)


# ---- Sidebar ----

with st.sidebar:
    st.markdown("## ✍️ AI Writing Tool")
    st.divider()

    api_key = st.text_input(
        "Gemini API Key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        placeholder="AIzaSy...",
        help="Google AI Studio (aistudio.google.com) で無料取得できます",
    )

    if api_key:
        genai.configure(api_key=api_key)
        st.session_state["api_configured"] = True
        st.success("API キー設定済み", icon="✅")
    else:
        st.session_state["api_configured"] = False
        st.caption("⚠️ API キーを入力してください")

    st.divider()

    tool = st.radio(
        "ツール",
        [
            "🏠 ホーム",
            "📝 ブログ記事執筆",
            "📧 メール返信文",
            "📋 文章要約",
            "✅ 文章校正・改善",
            "📱 SNS 投稿文",
            "🎨 文体・トーン変換",
            "💡 キャッチコピー生成",
        ],
    )

    st.divider()

    model_name = st.selectbox(
        "AI モデル",
        ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"],
        index=0,
        help="gemini-2.5-flash が高速でおすすめです",
    )


# ---- ホーム ----

if tool == "🏠 ホーム":
    st.title("✍️ AI ライティングツール")
    st.markdown(
        """
        **個人用 AI ライティングアシスタント**へようこそ。
        Gemini API を活用した、日本語対応のライティングツール集です。

        ---

        ### 🛠️ 利用可能なツール

        | ツール | 説明 |
        |--------|------|
        | 📝 ブログ記事執筆 | テーマとキーワードから本格的なブログ記事を生成 |
        | 📧 メール返信文 | 受信メールに対する返信文を自動作成 |
        | 📋 文章要約 | 長い文章を指定スタイルで要約 |
        | ✅ 文章校正・改善 | 文章の誤りを検出し改善提案 |
        | 📱 SNS 投稿文 | X / Instagram / LinkedIn 向け投稿文を生成 |
        | 🎨 文体・トーン変換 | 文章のトーンをフォーマル / カジュアル等に変換 |
        | 💡 キャッチコピー生成 | 商品・サービス向けキャッチコピーを生成 |

        ---

        ### 🚀 はじめ方

        1. **サイドバー**で Gemini API キーを入力
        2. 使いたい**ツールを選択**
        3. 必要な情報を入力して**生成ボタン**を押す

        > **API キーの取得:** [Google AI Studio](https://aistudio.google.com/app/apikey) で無料取得できます。
        """
    )


# ---- ブログ記事執筆 ----

elif tool == "📝 ブログ記事執筆":
    st.title("📝 ブログ記事執筆")
    st.caption("テーマやキーワードを入力すると、構成された記事を生成します")

    col1, col2 = st.columns([1, 2])

    with col1:
        topic = st.text_input("テーマ・タイトル *", placeholder="例：初心者のための Python 入門")
        keywords = st.text_input("キーワード", placeholder="例：Python, プログラミング, 入門")
        audience = st.text_input("ターゲット読者", placeholder="例：プログラミング初心者")
        tone = st.selectbox(
            "文体",
            ["わかりやすい解説調", "親しみやすいカジュアル", "専門的・フォーマル", "エンタメ・楽しい"],
        )
        length = st.selectbox(
            "文字数目安",
            ["800〜1200字（短め）", "1500〜2000字（標準）", "2500〜3000字（長め）"],
            index=1,
        )
        generate = st.button("📝 記事を生成", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 生成された記事")
        if generate:
            if not check_api():
                pass
            elif not topic:
                st.warning("テーマを入力してください")
            else:
                length_map = {
                    "800〜1200字（短め）": "800〜1200字",
                    "1500〜2000字（標準）": "1500〜2000字",
                    "2500〜3000字（長め）": "2500〜3000字",
                }
                prompt = f"""あなたはプロのブログライターです。以下の情報をもとに、魅力的なブログ記事を日本語で執筆してください。

テーマ: {topic}
キーワード: {keywords or "特になし"}
ターゲット読者: {audience or "一般読者"}
文体: {tone}
文字数目安: {length_map[length]}

以下の構成で、マークダウン形式で執筆してください：
# 魅力的なタイトル

## 導入（読者の興味を引く冒頭文）

## 本文（適切な見出し H2/H3 を使って構成）

## まとめ

SEO を意識した読みやすい文章で書いてください。"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)


# ---- メール返信文 ----

elif tool == "📧 メール返信文":
    st.title("📧 メール返信文")
    st.caption("受信したメールを貼り付けると、返信文を自動作成します")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### 受信メール")
        original_email = st.text_area(
            "受信メールの内容 *",
            height=200,
            placeholder="ここに受信したメールを貼り付けてください...",
        )
        st.markdown("#### 返信の設定")
        reply_notes = st.text_area(
            "返信メモ・要件",
            height=80,
            placeholder="例：承認します、来週水曜午後 3 時に会議を設定",
        )
        formality = st.selectbox(
            "丁寧さ",
            ["丁寧（ビジネス敬語）", "ふつう（一般的な敬語）", "カジュアル（友人・知人）"],
        )
        sender_name = st.text_input("差出人名（自分の名前）", placeholder="例：田中太郎")
        generate = st.button("📧 返信文を生成", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 生成された返信文")
        if generate:
            if not check_api():
                pass
            elif not original_email:
                st.warning("受信メールの内容を入力してください")
            else:
                formality_map = {
                    "丁寧（ビジネス敬語）": "ビジネス敬語を使った丁寧な返信",
                    "ふつう（一般的な敬語）": "一般的な敬語を使った返信",
                    "カジュアル（友人・知人）": "カジュアルで親しみやすい返信",
                }
                prompt = f"""あなたはメール文章の専門家です。以下の受信メールに対する返信文を作成してください。

【受信メール】
{original_email}

【返信の要件】
{reply_notes or "適切に返信してください"}

【文体】: {formality_map[formality]}
【差出人名】: {sender_name or "（未設定）"}

件名から本文まで完全な返信メールを作成してください。自然で読みやすい日本語で書いてください。"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)


# ---- 文章要約 ----

elif tool == "📋 文章要約":
    st.title("📋 文章要約")
    st.caption("長い文章を指定したスタイルで要約します")

    text_input = st.text_area(
        "要約したい文章 *",
        height=250,
        placeholder="ここに要約したい文章を貼り付けてください...",
    )

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        summary_style = st.selectbox(
            "要約スタイル",
            ["箇条書きポイント", "1 段落サマリー", "一文要約", "見出し＋ポイント形式"],
        )
    with col2:
        summary_length = st.selectbox(
            "要約の長さ",
            ["簡潔（100 字程度）", "標準（200〜300 字）", "詳しめ（400〜500 字）"],
            index=1,
        )
    with col3:
        st.write("")
        st.write("")
        generate = st.button("📋 要約する", type="primary", use_container_width=True)

    if generate:
        if not check_api():
            pass
        elif not text_input.strip():
            st.warning("要約する文章を入力してください")
        else:
            length_map = {
                "簡潔（100 字程度）": "100 字程度",
                "標準（200〜300 字）": "200〜300 字",
                "詳しめ（400〜500 字）": "400〜500 字",
            }
            style_map = {
                "箇条書きポイント": "重要なポイントを箇条書きで列挙",
                "1 段落サマリー": "1 つの段落にまとめた要約",
                "一文要約": "一文で全体を表す超簡潔な要約",
                "見出し＋ポイント形式": "見出しとポイントを組み合わせた構造化された要約",
            }
            prompt = f"""以下の文章を要約してください。

【要約スタイル】: {style_map[summary_style]}
【長さの目安】: {length_map[summary_length]}

【文章】
{text_input}

日本語で要約してください。元の文章の重要な内容を漏らさないようにしてください。"""

            st.markdown("#### 要約結果")
            result = st.write_stream(stream_generate(prompt, model_name))
            if result:
                copy_expander(result)


# ---- 文章校正・改善 ----

elif tool == "✅ 文章校正・改善":
    st.title("✅ 文章校正・改善")
    st.caption("文章の誤字脱字・表現・構成を改善します")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### 校正したい文章")
        text_input = st.text_area(
            "文章を入力 *",
            height=300,
            placeholder="校正・改善したい文章をここに入力...",
        )
        focus = st.multiselect(
            "改善の重点",
            ["誤字脱字・文法", "読みやすさ・流れ", "語彙・表現の豊かさ", "論理構成・構造", "丁寧さ・敬語"],
            default=["誤字脱字・文法", "読みやすさ・流れ"],
        )
        show_diff = st.checkbox("変更箇所の説明を表示", value=True)
        generate = st.button("✅ 校正・改善する", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 改善後の文章")
        if generate:
            if not check_api():
                pass
            elif not text_input.strip():
                st.warning("校正する文章を入力してください")
            else:
                focus_str = "、".join(focus) if focus else "全体的な改善"
                diff_note = (
                    "\n\n最後に【改善ポイント】として変更箇所と理由を箇条書きで説明してください。"
                    if show_diff
                    else ""
                )
                prompt = f"""あなたはプロの編集者・校正者です。以下の文章を校正・改善してください。

【改善の重点】: {focus_str}

【原文】
{text_input}

元の文章の意図・内容を変えず、{focus_str}を中心に改善した文章を出力してください。{diff_note}"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)


# ---- SNS 投稿文 ----

elif tool == "📱 SNS 投稿文":
    st.title("📱 SNS 投稿文生成")
    st.caption("X・Instagram・LinkedIn など各 SNS に最適化した投稿文を生成します")

    col1, col2 = st.columns([1, 1])

    with col1:
        topic = st.text_area(
            "投稿したい内容・テーマ *",
            height=120,
            placeholder="例：新しいカフェをオープンしました。手作りケーキと本格コーヒーを楽しめます。",
        )
        platforms = st.multiselect(
            "プラットフォーム",
            ["X（Twitter）", "Instagram", "LinkedIn", "Facebook", "Threads"],
            default=["X（Twitter）", "Instagram"],
        )
        tone = st.selectbox(
            "トーン",
            ["親しみやすい・カジュアル", "プロフェッショナル", "エネルギッシュ・熱量高め", "落ち着いた・上品"],
        )
        use_emoji = st.checkbox("絵文字を使用", value=True)
        use_hashtag = st.checkbox("ハッシュタグを追加", value=True)
        generate = st.button("📱 投稿文を生成", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 生成された投稿文")
        if generate:
            if not check_api():
                pass
            elif not topic.strip():
                st.warning("投稿内容を入力してください")
            elif not platforms:
                st.warning("プラットフォームを 1 つ以上選択してください")
            else:
                emoji_str = "絵文字を効果的に使用してください。" if use_emoji else "絵文字は使わないでください。"
                hashtag_str = "適切なハッシュタグを追加してください。" if use_hashtag else "ハッシュタグは不要です。"
                prompt = f"""あなたは SNS マーケティングの専門家です。以下の内容をもとに、各 SNS に最適化された投稿文を作成してください。

【投稿内容・テーマ】
{topic}

【プラットフォーム】: {"、".join(platforms)}
【トーン】: {tone}
{emoji_str}
{hashtag_str}

各プラットフォームの特性（文字数制限、ユーザー層、文化）に合わせた投稿文を、プラットフォームごとに分けて作成してください。"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)


# ---- 文体・トーン変換 ----

elif tool == "🎨 文体・トーン変換":
    st.title("🎨 文体・トーン変換")
    st.caption("文章のトーンや文体を自由に変換します")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("#### 元の文章")
        original_text = st.text_area(
            "文章を入力 *",
            height=250,
            placeholder="変換したい文章をここに入力...",
        )
        target_tone = st.selectbox(
            "変換先のトーン",
            [
                "フォーマル・ビジネス向け",
                "カジュアル・話し言葉",
                "丁寧・敬語（お客様向け）",
                "シンプル・わかりやすい",
                "アカデミック・論文調",
                "ポップ・若者向け",
                "プレスリリース風",
            ],
        )
        keep_meaning = st.checkbox("元の意味・内容を厳密に保持", value=True)
        generate = st.button("🎨 変換する", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 変換後の文章")
        if generate:
            if not check_api():
                pass
            elif not original_text.strip():
                st.warning("変換する文章を入力してください")
            else:
                meaning_note = "元の文章の意味・情報量を変えずに、" if keep_meaning else ""
                prompt = f"""以下の文章を指定したトーン・文体に変換してください。

【変換先トーン】: {target_tone}

{meaning_note}文体とトーンだけを変換してください。

【元の文章】
{original_text}

変換後の文章のみを出力してください。"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)


# ---- キャッチコピー生成 ----

elif tool == "💡 キャッチコピー生成":
    st.title("💡 キャッチコピー生成")
    st.caption("商品・サービス・コンセプト向けのキャッチコピーを生成します")

    col1, col2 = st.columns([1, 1])

    with col1:
        product = st.text_area(
            "商品・サービスの説明 *",
            height=150,
            placeholder="例：30 代向けオーガニックスキンケアブランド。天然成分のみを使用し、敏感肌にも優しい。",
        )
        target = st.text_input("ターゲット層", placeholder="例：30 代女性、健康意識が高い")
        style = st.selectbox(
            "コピーのスタイル",
            [
                "シンプル・ストレート",
                "感情に訴えかける",
                "ウィット・ユーモア",
                "権威・実績を強調",
                "問いかけ型",
                "ベネフィット強調",
            ],
        )
        count = st.slider("生成する数", min_value=3, max_value=10, value=5)
        generate = st.button("💡 キャッチコピーを生成", type="primary", use_container_width=True)

    with col2:
        st.markdown("#### 生成されたキャッチコピー")
        if generate:
            if not check_api():
                pass
            elif not product.strip():
                st.warning("商品・サービスの説明を入力してください")
            else:
                prompt = f"""あなたは一流のコピーライターです。以下の情報をもとに、印象的なキャッチコピーを {count} つ作成してください。

【商品・サービス】
{product}

【ターゲット層】: {target or "一般消費者"}
【コピーのスタイル】: {style}

{count} つの異なるアプローチのキャッチコピーを番号付きリストで提示してください。
各コピーの後に、そのコピーのポイントを 1 行で説明してください。
簡潔でインパクトのある日本語のキャッチコピーにしてください。"""

                result = st.write_stream(stream_generate(prompt, model_name))
                if result:
                    st.divider()
                    copy_expander(result)
