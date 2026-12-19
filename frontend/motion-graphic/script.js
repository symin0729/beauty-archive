/**
 * Beauty Archive - 20s Data Pipeline Motion Graphic Script
 * Exact Timing Timeline:
 *  0.0s - 4.0s : Scene 1 (Data Sources Appear Smoothly)
 *  4.0s - 10.0s: Scene 2 (Verification, Standardization & Track B Evidence with Connecting Flows)
 * 10.0s - 14.0s: Scene 3 (Data Converges into Central Database with Pulse Flows)
 * 14.0s - 20.0s: Scene 4 (Achievement Metrics Count Up & Final Slogan Reveal)
 * 20.0s+       : Final State Preserved
 */

document.addEventListener("DOMContentLoaded", () => {
    // Stage elements
    const svgConnections = document.getElementById("connections-group");
    const svgParticles = document.getElementById("particles-group");
    
    // Cards
    const srcProduct = document.getElementById("src-product");
    const srcIngredients = document.getElementById("src-ingredients");
    const srcMfds = document.getElementById("src-mfds");

    const valMfds = document.getElementById("val-mfds");
    const valSafety = document.getElementById("val-safety");
    const valKcia = document.getElementById("val-kcia");
    const valPaper = document.getElementById("val-paper");

    const statValMfds = document.getElementById("stat-val-mfds");
    const statValSafety = document.getElementById("stat-val-safety");
    const statValKcia = document.getElementById("stat-val-kcia");
    const statValPaper = document.getElementById("stat-val-paper");

    const dbCore = document.getElementById("db-core");

    const metProds = document.getElementById("met-prods");
    const metIngs = document.getElementById("met-ings");
    const metMaps = document.getElementById("met-maps");

    const cntProds = document.getElementById("cnt-prods");
    const cntIngs = document.getElementById("cnt-ings");
    const cntMaps = document.getElementById("cnt-maps");

    const finalBanner = document.getElementById("final-banner");

    // Header Titles
    const stageTitle = document.getElementById("stage-title");
    const stageSubtitle = document.getElementById("stage-subtitle");

    // Player controls
    const timerText = document.getElementById("timer-text");
    const progressBar = document.getElementById("progress-bar");
    const btnReplay = document.getElementById("btn-replay");
    const btnPause = document.getElementById("btn-pause");
    const pauseIcon = document.getElementById("pause-icon");

    // Animation & Timing Control (20s)
    const TOTAL_DURATION_MS = 20000;
    let startTime = null;
    let isPaused = false;
    let pauseOffset = 0;
    let animationFrameId = null;

    // Track state to trigger animations once
    let triggered = {};

    // Coordinates Map for Smooth Connecting Lines
    const POS = {
        srcProd: { x: 500, y: 300 },
        srcIng:  { x: 500, y: 540 },
        srcMfds: { x: 500, y: 780 },

        // Validator Cards
        valMfdsIn:   { x: 620, y: 240 },
        valMfdsOut:  { x: 1040, y: 240 },

        valSafetyIn:  { x: 620, y: 440 },
        valSafetyOut: { x: 1040, y: 440 },

        valKciaIn:   { x: 620, y: 640 },
        valKciaOut:  { x: 1040, y: 640 },

        valPaperIn:  { x: 620, y: 840 },
        valPaperOut: { x: 1040, y: 840 },

        // Central DB
        dbIn:  { x: 1140, y: 515 },
        dbOut: { x: 1390, y: 515 },

        // Metric Cards
        metProdIn: { x: 1480, y: 290 },
        metIngIn:  { x: 1480, y: 420 },
        metMapIn:  { x: 1480, y: 550 },
    };

    /**
     * Create smooth Bezier curve SVG path
     */
    function createCurve(p1, p2) {
        const dx = (p2.x - p1.x) * 0.5;
        return `M ${p1.x} ${p1.y} C ${p1.x + dx} ${p1.y}, ${p2.x - dx} ${p2.y}, ${p2.x} ${p2.y}`;
    }

    /**
     * Draw and animate a connection line (smoother stroke transition)
     */
    function drawConnection(id, p1, p2, colorClass = "active-blue") {
        let path = document.getElementById(id);
        if (!path) {
            path = document.createElementNS("http://www.w3.org/2000/svg", "path");
            path.setAttribute("id", id);
            path.setAttribute("class", `conn-path ${colorClass}`);
            path.setAttribute("d", createCurve(p1, p2));
            svgConnections.appendChild(path);

            const length = path.getTotalLength();
            path.style.strokeDasharray = length;
            path.style.strokeDashoffset = length;
            path.getBoundingClientRect(); // Trigger layout
            path.style.transition = "stroke-dashoffset 1.2s cubic-bezier(0.25, 1, 0.5, 1)";
            path.style.strokeDashoffset = "0";
        }
        return path;
    }

    /**
     * Spawn data particle flowing along path
     */
    function emitParticle(pathElement, duration = 1400) {
        if (!pathElement) return;
        const particle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
        particle.setAttribute("class", "flow-particle");
        svgParticles.appendChild(particle);

        const length = pathElement.getTotalLength();
        const start = performance.now();

        function animateParticle(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            const point = pathElement.getPointAtLength(progress * length);

            particle.setAttribute("cx", point.x);
            particle.setAttribute("cy", point.y);

            if (progress < 1) {
                requestAnimationFrame(animateParticle);
            } else {
                particle.remove();
            }
        }
        requestAnimationFrame(animateParticle);
    }

    /**
     * Number Counter Animation (Smoother easeOutExpo)
     */
    function countUp(element, target, duration = 2000) {
        const start = performance.now();
        function update(now) {
            const elapsed = now - start;
            const progress = Math.min(elapsed / duration, 1);
            // Ease out cubic
            const ease = 1 - Math.pow(1 - progress, 3);
            const current = Math.floor(ease * target);
            element.textContent = current.toLocaleString();

            if (progress < 1) {
                requestAnimationFrame(update);
            } else {
                element.textContent = target.toLocaleString();
            }
        }
        requestAnimationFrame(update);
    }

    /**
     * Reset everything to initial clean state
     */
    function resetAll() {
        triggered = {};
        svgConnections.innerHTML = "";
        svgParticles.innerHTML = "";

        // Reset cards
        [srcProduct, srcIngredients, srcMfds, valMfds, valSafety, valKcia, valPaper, metProds, metIngs, metMaps].forEach(c => {
            c.classList.remove("visible", "highlight");
        });

        // Reset validators status
        [statValMfds, statValSafety, statValKcia, statValPaper].forEach(s => {
            s.classList.remove("verified");
            s.innerHTML = `<span class="status-icon">⏳</span>`;
        });

        // Reset DB & Banner
        dbCore.classList.remove("visible", "pulse");
        finalBanner.classList.remove("visible");

        // Reset counters
        cntProds.textContent = "0";
        cntIngs.textContent = "0";
        cntMaps.textContent = "0";

        // Reset Header
        stageTitle.textContent = "데이터 수집 및 구축 파이프라인";
        stageSubtitle.textContent = "원천 데이터 수집부터 검증·정제, 통합 데이터베이스 구축까지";

        timerText.textContent = "00.00s";
        progressBar.style.width = "0%";
    }

    /**
     * Main Animation Timeline Dispatcher (20s Total)
     */
    function tick(timestamp) {
        if (!startTime) startTime = timestamp - pauseOffset;
        if (isPaused) return;

        const elapsed = timestamp - startTime;
        const progress = Math.min(elapsed / TOTAL_DURATION_MS, 1);

        // Update timer UI
        const seconds = (Math.min(elapsed, TOTAL_DURATION_MS) / 1000).toFixed(2);
        timerText.textContent = `${seconds.padStart(5, '0')}s`;
        progressBar.style.width = `${progress * 100}%`;

        // ==========================================
        // SCENE 1: 0.0s ~ 4.0s (Data Sources Appear 여유있게 등장)
        // ==========================================
        if (elapsed >= 500 && !triggered.src1) {
            triggered.src1 = true;
            srcProduct.classList.add("visible");
            stageTitle.textContent = "Scene 1: 원천 데이터 수집";
            stageSubtitle.textContent = "제품 정보, 전성분 데이터, 식약처 기능성 고시 데이터 수집";
        }
        if (elapsed >= 1500 && !triggered.src2) {
            triggered.src2 = true;
            srcIngredients.classList.add("visible");
        }
        if (elapsed >= 2500 && !triggered.src3) {
            triggered.src3 = true;
            srcMfds.classList.add("visible");
        }

        // ==========================================
        // SCENE 2: 4.0s ~ 10.0s (Verification & Cleansing 순차 검증)
        // ==========================================
        if (elapsed >= 4000 && !triggered.scene2Start) {
            triggered.scene2Start = true;
            stageTitle.textContent = "Scene 2: 데이터 검증, 표준화 및 정제";
            stageSubtitle.textContent = "식약처 1:1 대조, 의약품안전나라 안전기준, KCIA 성분사전 정규화, 연구 문헌 매핑";
        }

        // Flow 1: MFDS API 대조 (4.2s ~ 5.4s)
        if (elapsed >= 4200 && !triggered.val1) {
            triggered.val1 = true;
            valMfds.classList.add("visible");
            const p = drawConnection("line-src3-val1", POS.srcMfds, POS.valMfdsIn, "active-purple");
            emitParticle(p, 1100);
        }
        if (elapsed >= 5300 && !triggered.val1Ok) {
            triggered.val1Ok = true;
            statValMfds.classList.add("verified");
            statValMfds.innerHTML = `<span class="status-icon">✓</span>`;
            valMfds.classList.add("highlight");
        }

        // Flow 2: 의약품안전나라 고시 확인 (5.6s ~ 6.8s)
        if (elapsed >= 5600 && !triggered.val2) {
            triggered.val2 = true;
            valSafety.classList.add("visible");
            const p = drawConnection("line-src3-val2", POS.srcMfds, POS.valSafetyIn, "active-purple");
            emitParticle(p, 1100);
        }
        if (elapsed >= 6700 && !triggered.val2Ok) {
            triggered.val2Ok = true;
            statValSafety.classList.add("verified");
            statValSafety.innerHTML = `<span class="status-icon">✓</span>`;
            valSafety.classList.add("highlight");
        }

        // Flow 3: KCIA 성분사전 표준화 매칭 (7.0s ~ 8.2s)
        if (elapsed >= 7000 && !triggered.val3) {
            triggered.val3 = true;
            valKcia.classList.add("visible");
            const p = drawConnection("line-src2-val3", POS.srcIng, POS.valKciaIn, "active-blue");
            emitParticle(p, 1100);
        }
        if (elapsed >= 8100 && !triggered.val3Ok) {
            triggered.val3Ok = true;
            statValKcia.classList.add("verified");
            statValKcia.innerHTML = `<span class="status-icon">✓</span>`;
            valKcia.classList.add("highlight");
        }

        // Flow 4: 논문 및 연구 근거 Track B (8.4s ~ 9.6s)
        if (elapsed >= 8400 && !triggered.val4) {
            triggered.val4 = true;
            valPaper.classList.add("visible");
            const p = drawConnection("line-src2-val4", POS.srcIng, POS.valPaperIn, "active-blue");
            emitParticle(p, 1100);
        }
        if (elapsed >= 9500 && !triggered.val4Ok) {
            triggered.val4Ok = true;
            statValPaper.classList.add("verified");
            statValPaper.innerHTML = `<span class="status-icon">✓</span>`;
            valPaper.classList.add("highlight");
        }

        // ==========================================
        // SCENE 3: 10.0s ~ 14.0s (Data Integration into Central DB)
        // ==========================================
        if (elapsed >= 10200 && !triggered.dbAppear) {
            triggered.dbAppear = true;
            dbCore.classList.add("visible", "pulse");
            stageTitle.textContent = "Scene 3: 중앙 데이터베이스 통합";
            stageSubtitle.textContent = "검증 완료된 데이터가 RDB 관계형 모델로 결합·통합";

            // Draw Lines from Validators & Products to Central DB
            const p1 = drawConnection("line-val1-db", POS.valMfdsOut, POS.dbIn, "active-purple");
            const p2 = drawConnection("line-val2-db", POS.valSafetyOut, POS.dbIn, "active-purple");
            const p3 = drawConnection("line-val3-db", POS.valKciaOut, POS.dbIn, "active-blue");
            const p4 = drawConnection("line-val4-db", POS.valPaperOut, POS.dbIn, "active-blue");
            const p5 = drawConnection("line-src1-db", POS.srcProd, POS.dbIn, "active-pink");

            // Continuous pulse stream of particles into DB
            [p1, p2, p3, p4, p5].forEach((p, idx) => {
                setTimeout(() => emitParticle(p, 1200), idx * 200);
                setTimeout(() => emitParticle(p, 1200), idx * 200 + 1000);
            });
        }

        // ==========================================
        // SCENE 4: 14.0s ~ 20.0s (Achievement Metrics & Slogan)
        // ==========================================
        if (elapsed >= 14000 && !triggered.metricsAppear) {
            triggered.metricsAppear = true;
            stageTitle.textContent = "Scene 4: 데이터베이스 구축 성과";
            stageSubtitle.textContent = "제품·성분 데이터 검증 및 표준화 체계 구축";

            // Metric 1: Products (1,600)
            metProds.classList.add("visible");
            const pMet1 = drawConnection("line-db-met1", POS.dbOut, POS.metProdIn, "active-blue");
            emitParticle(pMet1, 800);
            countUp(cntProds, 1600, 1500);
        }

        if (elapsed >= 15500 && !triggered.metric2) {
            triggered.metric2 = true;
            // Metric 2: Ingredients (2,751)
            metIngs.classList.add("visible");
            const pMet2 = drawConnection("line-db-met2", POS.dbOut, POS.metIngIn, "active-blue");
            emitParticle(pMet2, 800);
            countUp(cntIngs, 2751, 1500);
        }

        if (elapsed >= 17000 && !triggered.metric3) {
            triggered.metric3 = true;
            // Metric 3: Mappings (59,598)
            metMaps.classList.add("visible");
            const pMet3 = drawConnection("line-db-met3", POS.dbOut, POS.metMapIn, "active-purple");
            emitParticle(pMet3, 800);
            countUp(cntMaps, 59598, 1800);
        }

        if (elapsed >= 18400 && !triggered.finalBanner) {
            triggered.finalBanner = true;
            finalBanner.classList.add("visible");
        }

        // Keep running until total duration reached
        if (elapsed < TOTAL_DURATION_MS) {
            animationFrameId = requestAnimationFrame(tick);
        } else {
            // Finished: Lock to 20.00s and keep final state
            timerText.textContent = "20.00s";
            progressBar.style.width = "100%";
        }
    }

    /**
     * Start / Restart Animation
     */
    function startAnimation() {
        if (animationFrameId) cancelAnimationFrame(animationFrameId);
        resetAll();
        startTime = null;
        isPaused = false;
        pauseOffset = 0;
        pauseIcon.innerHTML = `<path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>`;
        btnPause.innerHTML = `
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
            </svg>
            일시정지
        `;
        animationFrameId = requestAnimationFrame(tick);
    }

    /**
     * Pause / Resume
     */
    function togglePause() {
        if (isPaused) {
            // Resume
            isPaused = false;
            startTime = performance.now() - pauseOffset;
            btnPause.innerHTML = `
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                    <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
                </svg>
                일시정지
            `;
            animationFrameId = requestAnimationFrame(tick);
        } else {
            // Pause
            isPaused = true;
            if (startTime) pauseOffset = performance.now() - startTime;
            if (animationFrameId) cancelAnimationFrame(animationFrameId);
            btnPause.innerHTML = `
                <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor">
                    <path d="M8 5v14l11-7z"/>
                </svg>
                계속 재생
            `;
        }
    }

    // Auto-fit 1920x1080 canvas to browser window
    function handleResize() {
        const container = document.getElementById("canvas-container");
        const windowWidth = window.innerWidth;
        const windowHeight = window.innerHeight;
        
        const scaleX = windowWidth / 1920;
        const scaleY = windowHeight / 1080;
        const scale = Math.min(scaleX, scaleY);

        container.style.transform = `scale(${scale})`;
    }

    window.addEventListener("resize", handleResize);
    handleResize();

    // Event Listeners
    btnReplay.addEventListener("click", startAnimation);
    btnPause.addEventListener("click", togglePause);

    // Hide / Show Controls
    const playerControls = document.getElementById("player-controls");
    const btnHide = document.getElementById("btn-hide");

    function toggleControls() {
        if (playerControls.style.display === "none") {
            playerControls.style.display = "flex";
        } else {
            playerControls.style.display = "none";
        }
    }

    if (btnHide) {
        btnHide.addEventListener("click", toggleControls);
    }

    // Key 'S' : Capture Instant 1920x1080 Screenshot PNG download
    // Keyboard Shortcuts:
    // 'H' key : Toggle Hide / Show Control Bar
    // 'R' key : Replay
    // 'S' key : Save Snapshot PNG
    // Space   : Pause / Play
    window.addEventListener("keydown", (e) => {
        if (e.key === "h" || e.key === "H") {
            toggleControls();
        } else if (e.key === "r" || e.key === "R") {
            startAnimation();
        } else if (e.key === "s" || e.key === "S") {
            captureSnapshot();
        } else if (e.code === "Space") {
            e.preventDefault();
            togglePause();
        }
    });

    // Check URL parameter '?clean=1' or '?hide=1' to auto-hide controls
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get("clean") === "1" || urlParams.get("hide") === "1") {
        playerControls.style.display = "none";
    }

    // Direct Time Jump parameter (e.g. ?t=18200) for instant perfect screenshot capture
    const jumpTime = urlParams.get("t");
    if (jumpTime) {
        setTimeout(() => {
            const targetMs = parseInt(jumpTime, 10);
            startTime = performance.now() - targetMs;
            tick(performance.now());
            togglePause(); // freeze frame
        }, 300);
        return;
    }

    // Initial Auto Start (Safely trigger once DOM or Window is ready)
    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", startAnimation);
    } else {
        setTimeout(startAnimation, 100);
    }
});
