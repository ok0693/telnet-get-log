import sys
import time
import getpass
import telnetlib

USER = "admin"
# 機密情報をハードコードしないために実行時に入力させます
PASSWORD = getpass.getpass(f"Enter password for {USER}: ")
ENABLE_PASSWORD = getpass.getpass(f"Enter enable password for {USER}: ")

COMMANDS_FILE = "commands.txt"
HOSTS_FILE = "hosts.txt" # ここからIPを複数リストアップする

def main():
    # 実行したいコマンド一覧を読み込む
    try:
        with open(COMMANDS_FILE, "r", encoding="utf-8") as f:
            commands = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"エラー: {COMMANDS_FILE} が見つかりません。")
        sys.exit(1)

    # 接続先のIPリストを読み込む
    try:
        with open(HOSTS_FILE, "r", encoding="utf-8") as f:
            hosts = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"エラー: {HOSTS_FILE} が見つかりません。")
        sys.exit(1)

    # リストにある機器の数だけループさせる
    for host in hosts:
        print(f"\n[{host}] へ接続中...")
        try:
            tn = telnetlib.Telnet(host, timeout=5)
        except Exception as e:
            print(f"[{host}] 接続に失敗しました: {e}。スキップして次に進みます。")
            continue

        # == ログイン処理 ==
        # 特権モードに移行
        tn.read_until(b"sername: ", timeout=5)
        tn.write(USER.encode('ascii') + b"\n")
        
        if PASSWORD:
            tn.read_until(b"assword: ", timeout=5)
            tn.write(PASSWORD.encode('ascii') + b"\n")
        tn.write(b"enable\n")
        tn.read_until(b"assword: ", timeout=5)
        tn.write(ENABLE_PASSWORD.encode('ascii') + b"\n")


        # '>' や '#' などの特権モード後のプロンプトを待つ
        tn.read_until(b"#", timeout=5) 

        # 自動取得のためにページネーションを無効化 (Ciscoの例)
        tn.write(b"terminal length 0\n")
        tn.read_until(b"#", timeout=5)

        # ホストごとにログファイルを分ける
        log_file = f"result_{host.replace('.', '_')}.log"
        print(f"[{host}] コマンドを実行し、{log_file} に記録しています...")
        
        with open(log_file, "w", encoding="utf-8") as f_log:
            for cmd in commands:
                f_log.write(f"\n{'='*40}\n")
                f_log.write(f"Command: {cmd}\n")
                f_log.write(f"{'='*40}\n")
                
                # コマンド送信
                tn.write(cmd.encode('ascii') + b"\n")
                
                # 結果を読み取り
                output = tn.read_until(b"#", timeout=10).decode('ascii', errors='replace')
                f_log.write(output)

        # 機器からログアウト
        tn.write(b"exit\n")
        print(f"[{host}] 処理完了しました。")

    print("\nすべてのホストへの処理が完了しました！")

if __name__ == "__main__":
    main()
