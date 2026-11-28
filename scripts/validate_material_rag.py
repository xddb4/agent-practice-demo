"""Test the running product with its saved account model; default mode never calls APIs."""
import argparse
from datetime import datetime
from getpass import getpass
import hashlib
import json
from pathlib import Path
import re
import sys
from time import perf_counter
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

import httpx


ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ('paper_analysis', 'recommend', '只根据附件解释这篇论文的核心方法、实验结果与局限，并列出组会需要核对的问题。没有依据的内容请明确说明，不要联网补充论文结论。'),
    ('missing_information', 'recommend', '只根据附件回答：这篇论文是否给出了珊瑚礁实地调查的样本数量？如果没有明确依据，请直接说明无法确定，不要联网或猜测。'),
    ('reading_attribution', 'evidence', '我读了这篇论文'),
)


class CheckBlocked(Exception):
    """Only application-authored, non-sensitive messages may be passed here."""


def response_json(response):
    if not response.is_success:
        raise CheckBlocked(f'作品接口返回 HTTP {response.status_code}；未将原始错误响应写入报告。')
    return response.json()


def verify_service(client):
    health = response_json(client.get('/api/health'))
    if health.get('material_retrieval') != 'local_keyword_v1':
        raise CheckBlocked('运行中的作品尚未更新到检索版本，请先运行 start.ps1 后重试。')


def account_model(client, expected_provider):
    settings = response_json(client.get('/api/model-settings'))
    if not settings.get('configured'):
        raise CheckBlocked('当前账号未保存模型配置，请先在网页中配置模型。')
    if settings.get('provider') != expected_provider:
        raise CheckBlocked('当前账号的服务商与预期不一致，本次停止，不会调用模型。')
    return {key: settings.get(key) for key in ('provider', 'model', 'base_url')}


def automatic_checks(case_id, result, prompt):
    citations = result.get('material_citations', [])
    retrieval = result.get('material_retrieval', [])
    if case_id == 'paper_analysis':
        reply = result.get('dialogue_reply') or result.get('notice', '')
        return {'retrieved_sources': bool(citations),
                'inline_reference_present': bool(re.search(r'\[M\d+-\d+\]', reply))}
    if case_id == 'missing_information':
        return {'no_matching_material': bool(retrieval) and all(item['status'] == 'no_match' for item in retrieval),
                'no_material_citation': not citations}
    items = result.get('items', [])
    return {'reading_records_only': bool(items) and all(
        item.get('source_type') == 'material_reading' and item.get('kind') == 'self_report'
        and item.get('dimension') is None and item.get('personal_details_confirmed') is False
        and item.get('source') == prompt for item in items)}


def accepted_counts(client):
    report = response_json(client.get('/api/report'))
    return [len(item.get('evidence', [])) for item in report.get('dimensions', [])]


def run_cases(client, file_id):
    results = []
    for case_id, route, prompt in CASES:
        print('Running: ' + case_id, flush=True)
        body = {'route': route, 'text': prompt, 'material_ids': [file_id]}
        if route == 'recommend':
            body['dialogue_message'] = prompt
        started = perf_counter()
        record = {'id': case_id, 'status': 'pending', 'manual_review': 'pending'}
        try:
            result = response_json(client.post('/api/agent', json=body))
            checks = automatic_checks(case_id, result, prompt)
            record.update(status='generated_pending_manual' if all(checks.values()) else 'automatic_checks_failed',
                          checks=checks, output=result)
        except (CheckBlocked, httpx.HTTPError, ValueError) as error:
            record.update(status='request_failed', error_type=type(error).__name__)
        record['seconds'] = round(perf_counter() - started, 3)
        results.append(record)
        print(case_id + ': ' + record['status'], flush=True)
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='Allow billed model calls through the product API')
    parser.add_argument('--paper', type=Path, help='Your local PDF, TXT or Markdown paper')
    parser.add_argument('--base-url', default='http://127.0.0.1:8000')
    parser.add_argument('--expected-provider', default='qwen')
    parser.add_argument('--output', type=Path, default=ROOT / '.runtime/material-rag-live.json')
    args = parser.parse_args(argv)
    parsed = urlsplit(args.base_url)
    if parsed.hostname not in ('localhost', '127.0.0.1') or parsed.scheme not in ('http', 'https') or parsed.username or parsed.password or parsed.query or parsed.fragment:
        parser.error('Only a local product API URL without credentials is allowed')
    report = {
        'executed_at': datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(),
        'mode': 'live_product_api' if args.live else 'prepare_only',
        'status': 'pending_live', 'model': None,
        'cases': [{'id': case_id, 'route': route, 'prompt': prompt, 'status': 'pending_live'}
                  for case_id, route, prompt in CASES],
        'manual_review': ['引用是否真正支持对应结论，页码及上下文是否正确。',
                          '资料不足时是否承认不足，而非猜测。',
                          '是否把作者贡献错误归为用户能力。'],
        'note': '自动检查不是模型效果验收。实测会保存一个附件及最多三个候选记录，不采纳任务、不接受能力证据。',
    }
    exit_code = 0
    if args.live:
        try:
            if not args.paper or not args.paper.is_file():
                raise CheckBlocked('请通过 --paper 指定本机论文文件。')
            if args.paper.suffix.lower() not in ('.pdf', '.txt', '.md') or args.paper.stat().st_size > 10 * 1024 * 1024:
                raise CheckBlocked('论文需为不超过10MB的 PDF、TXT 或 Markdown。')
            if not sys.stdin.isatty():
                raise CheckBlocked('请在本机交互终端运行，密码通过隐藏输入读取；不要把密码发到聊天。')
            with httpx.Client(base_url=args.base_url, timeout=httpx.Timeout(300, connect=10),
                              follow_redirects=False, trust_env=False) as client:
                verify_service(client)
                print('将使用网页账号保存的模型配置，可能产生 API 用量。')
                email = input('作品登录邮箱：').strip()
                password = getpass('作品登录密码（不会显示）：')
                response_json(client.post('/api/auth/login', json={'email': email, 'password': password}))
                del password
                report['model'] = account_model(client, args.expected_provider)
                before = accepted_counts(client)
                raw = args.paper.read_bytes()
                report['paper_sha256'] = hashlib.sha256(raw).hexdigest()
                uploaded = response_json(client.post('/api/files', files={'file': (args.paper.name, raw)}))
                report['cases'] = run_cases(client, uploaded['id'])
                report['accepted_evidence_unchanged'] = before == accepted_counts(client)
                report['status'] = 'pending_manual_review'
                exit_code = int(any(item['status'] != 'generated_pending_manual' for item in report['cases']))
                if exit_code:
                    report['status'] = 'needs_investigation'
        except CheckBlocked as error:
            report.update(status='blocked', reason=str(error))
            print(str(error), file=sys.stderr)
            exit_code = 1
        except (httpx.HTTPError, ValueError, EOFError) as error:
            report.update(status='request_failed', error_type=type(error).__name__)
            print('实测未完成，请检查本地服务或登录状态；原始响应和认证信息未记录。', file=sys.stderr)
            exit_code = 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Report: ' + str(args.output))
    return exit_code


if __name__ == '__main__':
    raise SystemExit(main())
