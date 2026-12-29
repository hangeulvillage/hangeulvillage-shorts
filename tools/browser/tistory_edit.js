// Replace the body and title of a Tistory post from files (no pasting of the HTML).
// 1. Open https://jiwongeumradar.tistory.com/manage/newpost/<N>?type=post (new post: /manage/newpost).
// 2. Run STEP 1. Then `find` "claude post file" and `file_upload` tistory/post.html to it
//    (the file must be under /home/claude, not in a hidden folder, not /tmp).
// 3. Run STEP 2 with the title from post.json. Then real keys: click in the body, ctrl+End, space, BackSpace.
// 4. 완료 -> check 공개 -> 공개 발행. Read the public page back.

// STEP 1
(() => { window.alert = m => console.log(m); window.confirm = () => true;
  const i = document.createElement('input'); i.type = 'file'; i.id = 'claude-post-file';
  i.setAttribute('aria-label', 'claude post file');
  i.style.cssText = 'position:fixed;top:4px;left:300px;z-index:99999'; document.body.appendChild(i); return 'ok'; })();

// STEP 2
const f = document.querySelector('#claude-post-file'), html = await f.files[0].text(), title = '__TITLE__';
const ed = tinymce.activeEditor; ed.focus(); ed.setContent(html); ed.undoManager.add(); ed.fire('change');
const t = document.querySelector('#post-title-inp');
Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(t, title);
t.dispatchEvent(new Event('input', {bubbles: true})); t.dispatchEvent(new Event('change', {bubbles: true}));
f.remove();
JSON.stringify({file: html.length, body: ed.getContent().length, chars: ed.getContent({format: 'text'}).length, title: t.value});
