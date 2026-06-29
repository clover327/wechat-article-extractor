import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const root = path.resolve(import.meta.dirname, "..");
const require = createRequire(import.meta.url);
const { extract } = require("./extract.js");

const skill = fs.readFileSync(path.join(root, "SKILL.md"), "utf8");
assert.match(skill, /wechat-article-to-markdown/);
assert.match(skill, /搜狗微信/);
assert.ok(fs.existsSync(path.join(root, "scripts", "sogou_search.py")));
assert.ok(fs.existsSync(path.join(root, "scripts", "extract.js")));

const html = `
<html>
  <head>
    <meta name="author" content="Michael" />
    <script>
      var msg_title = '测试标题';
      var msg_desc = '测试摘要';
      var msg_link = 'https://mp.weixin.qq.com/s/test';
      var msg_source_url = '';
      var biz = 'MzTest';
      var sn = 'abc';
      var mid = '123';
      var idx = '1';
      var user_name = 'gh_test';
      var nick_name = '测试公众号';
      var hd_head_img = 'https://example.com/avatar.png';
    </script>
  </head>
  <body>
    <div class="profile_nickname">测试公众号</div>
    <div id="js_content"><p>正文内容</p></div>
  </body>
</html>
`;

const result = await extract(html, {
  url: "https://mp.weixin.qq.com/s/test",
  shouldReturnContent: true,
});

assert.equal(result.done, true);
assert.equal(result.data.msg_title, "测试标题");
assert.equal(result.data.account_name, "测试公众号");
assert.match(result.data.msg_content, /正文内容/);

console.log("Smoke test passed");
