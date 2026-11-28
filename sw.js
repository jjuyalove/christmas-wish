/* 크리스마스 소원 나무 - 최소 서비스 워커
   스마트폰 "홈 화면에 추가" 시 주소창 없는 앱(standalone)으로 설치되기 위한 조건을 채웁니다.
   별도 캐시를 두지 않고 항상 네트워크에서 최신 화면을 받아오므로, 수정한 내용이 바로 반영됩니다. */
self.addEventListener('install', () => {
    self.skipWaiting();
});

self.addEventListener('activate', (event) => {
    event.waitUntil(self.clients.claim());
});

self.addEventListener('fetch', (event) => {
    if (event.request.method !== 'GET') return;
    event.respondWith(fetch(event.request));
});
