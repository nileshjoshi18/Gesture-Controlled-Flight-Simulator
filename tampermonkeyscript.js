// ==UserScript==
// @name         GeoFS AI Raw Hijack
// @match        https://www.geo-fs.com/geofs.php*
// @grant        unsafeWindow
// ==/UserScript==

(function() {
    const gameWindow = (typeof unsafeWindow !== 'undefined') ? unsafeWindow : window;
    const socket = new WebSocket('ws://localhost:8765');

    gameWindow.aiData = { pitch: 0, roll: 0, yaw: 0, throttle: 0.5 };

    socket.onmessage = (e) => {
        gameWindow.aiData = JSON.parse(e.data);
    };

    let init = setInterval(() => {
        const controls = gameWindow.controls;
        if (controls && gameWindow.geofs?.aircraft?.instance) {
            clearInterval(init);

            // Kill native keyboard
            controls.updateKeyboard = function() {};

            setInterval(() => {
                // If you want the AI to work, YOU must turn off the Autopilot in-game.
                // We are no longer forcing it off automatically.
                controls.pitch = gameWindow.aiData.pitch;
                controls.rawPitch = gameWindow.aiData.pitch;
                controls.roll = gameWindow.aiData.roll;
                controls.yaw = gameWindow.aiData.yaw;
                controls.throttle = gameWindow.aiData.throttle;
            }, 10);
        }
    }, 1000);
})();