/* 크리스마스 소원 나무 - 최소 서비스 워커
   스마트폰 "홈 화면에 추가" 시 주소창 없는 앱(standalone)으로 설치되기 위한 조건을 채웁니다.

   ★ 캐시 정책
     · 예전에는 fetch를 그대로 통과시켰지만, 카카오톡·인앱 브라우저가 옛 화면(max-age=600)을
       오래 들고 있어 "친구 목록·기능이 다르게 보이는" 일이 있었다.
     · 지금은 화면(HTML) 요청을 항상 네트워크에서 '캐시 없이'(no-store) 새로 받는다.
     · 예전 버전이 남긴 캐시가 있으면 activate 때 모두 지운다.
*/
self.addEventListener('install', () => {
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil((async () => {
        try {
            const keys = await caches.keys();
            await Promise.all(keys.map((k) => caches.delete(k)));
        } catch (e) {}
        try { await self.clients.claim(); } catch (e) {}
    })());
});

self.addEventListener('fetch', (event) => {
    const req = event.request;
    if (req.method !== 'GET') return;

    // 화면 이동(HTML)은 언제나 최신으로 — 옛 화면이 남아 참여자가 다르게 보이는 일을 막는다
    if (req.mode === 'navigate') {
        event.respondWith(
            fetch(req, { cache: 'no-store' }).catch(() => fetch(req))
        );
        return;
    }

    // 그 밖의 파일(이미지·음악)은 브라우저 기본 동작을 따른다
    event.respondWith(fetch(req));
});
