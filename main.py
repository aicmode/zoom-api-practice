import os
import sys
from datetime import datetime, timedelta
from urllib.parse import quote
from zoneinfo import ZoneInfo

import requests
from dotenv import load_dotenv


# .envファイルを読み込む
load_dotenv()

ZOOM_ACCOUNT_ID = os.getenv("ZOOM_ACCOUNT_ID")
ZOOM_CLIENT_ID = os.getenv("ZOOM_CLIENT_ID")
ZOOM_CLIENT_SECRET = os.getenv("ZOOM_CLIENT_SECRET")
ZOOM_USER_ID = os.getenv("ZOOM_USER_ID")


def check_environment_variables():
    """必要な環境変数が設定されているか確認する"""
    required_variables = {
        "ZOOM_ACCOUNT_ID": ZOOM_ACCOUNT_ID,
        "ZOOM_CLIENT_ID": ZOOM_CLIENT_ID,
        "ZOOM_CLIENT_SECRET": ZOOM_CLIENT_SECRET,
        "ZOOM_USER_ID": ZOOM_USER_ID,
    }

    missing_variables = [
        name for name, value in required_variables.items() if not value
    ]

    if missing_variables:
        print("❌ 次の環境変数が設定されていません。")
        for variable in missing_variables:
            print(f"- {variable}")
        sys.exit(1)


def get_access_token():
    """Server-to-Server OAuthのアクセストークンを取得する"""
    token_url = "https://zoom.us/oauth/token"

    params = {
        "grant_type": "account_credentials",
        "account_id": ZOOM_ACCOUNT_ID,
    }

    try:
        response = requests.post(
            token_url,
            params=params,
            auth=(ZOOM_CLIENT_ID, ZOOM_CLIENT_SECRET),
            timeout=30,
        )

        response.raise_for_status()
        return response.json()["access_token"]

    except requests.RequestException as error:
        print("❌ アクセストークンの取得に失敗しました。")

        if error.response is not None:
            print(f"ステータスコード: {error.response.status_code}")
            print(f"エラー内容: {error.response.text}")
        else:
            print(f"エラー内容: {error}")

        sys.exit(1)


def create_zoom_meeting(access_token):
    """Zoom会議を作成する"""
    encoded_user_id = quote(ZOOM_USER_ID, safe="")
    meeting_url = (
        f"https://api.zoom.us/v2/users/{encoded_user_id}/meetings"
    )

    # 現在時刻から1時間後を会議開始時刻に設定
    japan_time = ZoneInfo("Asia/Tokyo")
    start_time = datetime.now(japan_time) + timedelta(hours=1)
    formatted_start_time = start_time.replace(
        second=0,
        microsecond=0,
    ).strftime("%Y-%m-%dT%H:%M:%S")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    meeting_data = {
        "topic": "Zoom API Practice Meeting",
        "type": 2,
        "start_time": formatted_start_time,
        "duration": 30,
        "timezone": "Asia/Tokyo",
        "agenda": "Zoom APIを使用して作成したテスト会議です。",
        "password": "Kaito2026!",
        "settings": {
            "host_video": True,
            "participant_video": False,
            "join_before_host": False,
            "waiting_room": True,
            "mute_upon_entry": True,
            "auto_recording": "none",
        },
    }

    try:
        response = requests.post(
            meeting_url,
            headers=headers,
            json=meeting_data,
            timeout=30,
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        print("❌ Zoom会議の作成に失敗しました。")

        if error.response is not None:
            print(f"ステータスコード: {error.response.status_code}")
            print(f"エラー内容: {error.response.text}")
        else:
            print(f"エラー内容: {error}")

        sys.exit(1)


def main():
    """メイン処理"""
    check_environment_variables()

    print("Zoom APIへ接続しています...")

    access_token = get_access_token()
    meeting = create_zoom_meeting(access_token)

    print("\n✅ Zoom会議を作成しました！")
    print("--------------------------------")
    print(f"会議名: {meeting.get('topic')}")
    print(f"会議ID: {meeting.get('id')}")
    print(f"パスワード: {meeting.get('password')}")
    print(f"開始時刻: {meeting.get('start_time')}")
    print(f"参加リンク: {meeting.get('join_url')}")
    print("--------------------------------")


if __name__ == "__main__":
    main()