# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：EUV70INUWEO2Q
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-14T06:58:47.564000+00:00 2026/12/14/[$LATEST]966c01bee809402b9ffacdea4cf2b169 Using model: us.amazon.nova-lite-v1:0
2026-12-14T06:58:48.705000+00:00 2026/12/14/[$LATEST]966c01bee809402b9ffacdea4cf2b169 Bedrock response: {"output": {"message": {"content": [{"text": "光合成は植物が太陽光を利用してエネルギーを作り出す過程です。葉緑体に存在する葉緑素が光を吸収し、水と二酸化炭素を利用します。この過程で光エネルギーが化学エネルギーに変換され、糖が生成されます。生成された酸素は副産物として放出されます。最終的に、植物はこの糖をエネルギー源として利用し、成長や生存に役立てます。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 103, "totalTokens": 117, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-14T06:58:48.724000+00:00 2026/12/14/[$LATEST]966c01bee809402b9ffacdea4cf2b169 REPORT RequestId: 719adb72-ab3f-4c88-bf7e-82b917641449    Duration: 2847.01 ms     Billed Duration: 3170 ms        Memory Size: 128 MB     Max Memory Used: 90 MB  Init Duration: 322.56 ms
```

- 気づき・疑問：plan で作成予定だった 36 件が、apply でもすべて作成された。
  既存リソースの変更や削除はどちらも 0 件だった。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：実装（復元後の動作確認まで）
- やったこと：Terraform でチャットアプリを AWS にデプロイし、回答の生成と未認証時のアクセス制限を確認した。
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - 動作：2026年12月14日 06:58:47（UTC）に `us.amazon.nova-lite-v1:0` が呼び出され、光合成について5文の回答が返った。
    入力は14トークン、出力は103トークンで、終了理由は `end_turn` だった。
    Lambda の実行時間は 2,847.01 ms、最大メモリ使用量は 90 MB だった。
  - 公開範囲：URL を知っていればログイン画面を開けるが、ログインできるのは事前に登録されたユーザーだけで、一般の利用者は新規登録できない。
    認証トークンなしでチャット API に POST すると `HTTP/2 401` が返った。
  - 構成：S3 に保存した画面を CloudFront が配信し、Cognito がユーザーを認証する。
    API Gateway がトークンを検証し、Lambda が Bedrock を呼び出して回答を生成する。
    実行ログは CloudWatch Logs で確認した。
  - 月額試算：講義資料95ページの例に合わせ、100人が1日10回、月20日利用すると仮定した（月20,000回）。
    毎回の入出力量が今回と同じと仮定し、[AWS の単価表](https://aws.amazon.com/blogs/machine-learning/prompting-for-the-best-price-performance/)にある Nova Lite の100万トークンあたり入力0.06米ドル、出力0.24米ドルを用いた。
    入力分は 20,000 × 14 × 0.06 ÷ 1,000,000 = 0.0168 米ドル、出力分は 20,000 × 103 × 0.24 ÷ 1,000,000 = 0.4944 米ドルとなる。
    無料枠適用前の推論費用は月額 0.5112 米ドル（約0.51米ドル）で、Lambda、API Gateway、CloudFront、S3、CloudWatch Logs などの料金は別途かかる。
- AI ツールを使った箇所と、自分で確かめた範囲：ChatGPT を使って手順を整理し、月額試算と解答の下書きに利用した。
  自分で Codespaces 上で Terraform を実行し、plan と apply の件数を確認した。
  また、curl と AWS CLI を実行し、未認証時の応答と Lambda のログを取得した。
- 気づき・疑問：今回の例では出力トークンの費用が推論費用の約97%を占めた。
  出力の上限を下げると、回答の内容や完結性にどの程度影響するのか気になった。

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：回答の長さと完結性への影響を調べるため、`simplechat/lambda/index.py` の `maxTokens` を 512 から 32 に変更した。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`
  `aws_lambda_function.chat` の `source_code_hash` が変わり、既存の Lambda 関数だけが更新対象となった。
- 変更の前後の結果（同じ質問での違い）：変更前は光合成について5文の回答が返り、出力は103トークン、終了理由は `end_turn` だった。
  変更後は32トークンで上限に達し、2文目の「葉緑体内の葉緑素」で回答が途切れた（`max_tokens`）。
  入力も14トークンから135トークンに増えており、会話履歴が含まれた可能性がある。
  この2回の結果だけでは、出力上限の変更が実行時間に与えた影響は判断できない。
- 戻し方と、戻した結果：`simplechat/lambda/index.py` の `maxTokens` を 32 から 512 に戻し、Terraform で再デプロイした。
  適用結果は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` だった。
  復元後は光合成について5文の回答が最後まで生成され、終了理由が `max_tokens` から `end_turn` に戻った。
  入力は186トークン、出力は107トークン、合計は293トークンで、Lambda の実行時間は 2,808.28 ms だった。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：後で行う（予定の時期：　12/20　）
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
