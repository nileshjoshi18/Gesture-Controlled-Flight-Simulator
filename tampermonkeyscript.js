// ==UserScript==
// @name         GeoFS AI Rigorous Telemetry - Multi-Path
// @match        https://www.geo-fs.com/geofs.php*
// @grant        unsafeWindow
// ==/UserScript==
//install tampermonkey extension on chromestore and paste the following script
(function() {
    const gameWindow = (typeof unsafeWindow !== 'undefined') ? unsafeWindow : window;
    const socket = new WebSocket('ws://localhost:8765');

    gameWindow.aiData = { pitch: 0, roll: 0, yaw: 0 };
    gameWindow.stopLogging = false;

    socket.onmessage = (event) => {
        gameWindow.aiData = JSON.parse(event.data);
    };

    // REQUIREMENT: 5-Second Comparison Table
    setInterval(() => {
        const ac = gameWindow.geofs?.aircraft?.instance;
        if (ac && !gameWindow.stopLogging) {
            // SEARCHING MULTIPLE DATA PATHS
            // Path A: absRotation (Raw world rotation)
            // Path B: state (Physics state)
            // Path C: htr (Heading, Tilt, Roll)
            const actualPitch = ac.absRotation?.[0] || ac.state?.pitch || ac.htrPitch || 0;
            const actualRoll  = ac.absRotation?.[2] || ac.state?.roll  || ac.htrRoll  || 0;
            const actualYaw   = ac.absRotation?.[1] || ac.state?.yaw   || ac.htrYaw   || 0;

            const altitude = ac.altitude || (ac.llaLocation ? ac.llaLocation[2] : 0);

            console.clear();
            console.log("%c === AI INPUT VS AIRCRAFT PARAMETERS ===", "color: #00ff00; font-weight: bold;");
            console.table({
                "PITCH (Elevator)": { "AI_Input": gameWindow.aiData.pitch.toFixed(3), "Actual_State": actualPitch.toFixed(3) },
                "ROLL (Aileron)":   { "AI_Input": gameWindow.aiData.roll.toFixed(3),  "Actual_State": actualRoll.toFixed(3) },
                "YAW (Rudder)":     { "AI_Input": gameWindow.aiData.yaw.toFixed(3),   "Actual_State": actualYaw.toFixed(3) },
                "ALTITUDE":         { "AI_Input": "N/A", "Actual_State": Math.round(altitude) + " ft" }
            });
            console.log("Type 'stopLogging = true' to stop this display.");
        }
    }, 5000);

    // High-Frequency Control Injection
    let hijack = setInterval(() => {
        const controls = gameWindow.controls;
        if (controls && gameWindow.geofs?.aircraft?.instance) {
            controls.updateKeyboard = function() {};
            gameWindow.geofs.preferences.mouseControl = false;

            setInterval(() => {
                controls.pitch = gameWindow.aiData.pitch;
                controls.rawPitch = gameWindow.aiData.pitch;
                controls.roll = gameWindow.aiData.roll;
                controls.yaw = gameWindow.aiData.yaw;
            }, 10);
            clearInterval(hijack);
        }
    }, 1000);
})();