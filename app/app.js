// App Orchestrations for verifyJob

// Sample Datasets for Testing
const SAMPLES = {
    real: {
        title: "Senior React Developer",
        hasLogo: true,
        hasQuestions: true,
        isTelecommuting: true,
        profile: "We are an established digital product studio founded in 2016. We design, build, and scale software systems for high-growth tech companies. Our global team of 120 engineers, designers, and product managers works across 15 countries.",
        description: "We are looking for a Senior React Developer to lead the frontend architecture of our primary enterprise software platform. You will collaborate closely with UI/UX designers and backend developers to build highly interactive, accessible, and performant web interfaces. You will also mentor junior developers and advocate for clean code guidelines.",
        requirements: "5+ years of software engineering experience. Expertise in React, TypeScript, Next.js, and modern state management (Zustand, Redux). Strong understanding of Web Accessibility (WCAG 2.1 AA) and web performance tuning.",
        benefits: "Competitive salary ($110,000 - $140,000), comprehensive health, dental, and vision insurance, annual learning stipend of $2,000, 25 days paid vacation, and flexible remote work setups."
    },
    fake: {
        title: "Work From Home Data Entry Assistant (Immediate Start / No Experience)",
        hasLogo: false,
        hasQuestions: false,
        isTelecommuting: true,
        profile: "", // Typically empty in scam postings
        description: "URGENT HIRING! We are seeking remote data entry assistants to start working immediately. This position allows you to work part-time or full-time from the comfort of your own home. The job involves copying and pasting data from digital PDF documents into our Excel online spreadsheets. No experience is needed, and you will be trained on the job. Earn fast cash daily!",
        requirements: "Must own a desktop or laptop computer with stable internet. Ability to type 30 words per minute. Reliable worker with a positive attitude. Basic knowledge of computer systems.",
        benefits: "$35 - $45 per hour, weekly payouts via wire transfer or Paypal, work at any hour of the day, health card after 6 months."
    }
};

document.addEventListener("DOMContentLoaded", () => {
    // DOM Elements
    const body = document.body;
    const themeToggleBtn = document.getElementById("theme-toggle");
    const themeIcon = document.getElementById("theme-icon");

    const form = document.getElementById("job-form");
    const jobTitle = document.getElementById("job-title");
    const hasLogo = document.getElementById("has-logo");
    const hasQuestions = document.getElementById("has-questions");
    const isTelecommuting = document.getElementById("is-telecommuting");
    const companyProfile = document.getElementById("company-profile");
    const jobDescription = document.getElementById("job-description");
    const jobRequirements = document.getElementById("job-requirements");
    const jobBenefits = document.getElementById("job-benefits");

    const btnPredict = document.getElementById("btn-predict");
    const btnText = document.getElementById("btn-text");
    const btnSpinner = document.getElementById("btn-spinner");

    const resultEmpty = document.getElementById("result-empty");
    const resultContent = document.getElementById("result-content");
    const predictionBadge = document.getElementById("prediction-badge");
    const predictionText = document.getElementById("prediction-text");
    const confidenceVal = document.getElementById("confidence-val");
    const confidenceBar = document.getElementById("confidence-bar");

    const demoAlert = document.getElementById("demo-alert");
    const demoReasons = document.getElementById("demo-reasons");

    const insightLogo = document.getElementById("insight-logo");
    const insightText = document.getElementById("insight-text");

    // Theme Switcher Logic
    const currentTheme = localStorage.getItem("theme") || "dark";
    if (currentTheme === "light") {
        body.classList.add("light-theme");
        themeIcon.className = "fa-solid fa-sun";
    }

    themeToggleBtn.addEventListener("click", () => {
        if (body.classList.contains("light-theme")) {
            body.classList.remove("light-theme");
            themeIcon.className = "fa-solid fa-moon";
            localStorage.setItem("theme", "dark");
        } else {
            body.classList.add("light-theme");
            themeIcon.className = "fa-solid fa-sun";
            localStorage.setItem("theme", "light");
        }
    });

    // Load sample listeners
    document.getElementById("btn-sample-real").addEventListener("click", (e) => {
        e.preventDefault();
        loadSample("real");
    });

    document.getElementById("btn-sample-fake").addEventListener("click", (e) => {
        e.preventDefault();
        loadSample("fake");
    });

    function loadSample(type) {
        const sample = SAMPLES[type];
        jobTitle.value = sample.title;
        hasLogo.checked = sample.hasLogo;
        hasQuestions.checked = sample.hasQuestions;
        isTelecommuting.checked = sample.isTelecommuting;
        companyProfile.value = sample.profile;
        jobDescription.value = sample.description;
        jobRequirements.value = sample.requirements;
        jobBenefits.value = sample.benefits;
    }

    // Handle Form Submission
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        // UI State: Loading
        btnPredict.disabled = true;
        btnText.textContent = "Verifying...";
        btnSpinner.style.display = "inline-block";

        const payload = {
            title: jobTitle.value,
            company_profile: companyProfile.value,
            description: jobDescription.value,
            requirements: jobRequirements.value,
            benefits: jobBenefits.value,
            telecommuting: isTelecommuting.checked ? 1 : 0,
            has_company_logo: hasLogo.checked ? 1 : 0,
            has_questions: hasQuestions.checked ? 1 : 0
        };

        try {
            const response = await fetch("/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) {
                throw new Error("API response error");
            }

            const data = await response.json();
            renderResults(data, payload);
        } catch (error) {
            console.error("Error making prediction:", error);
            alert("Error: Make sure your FastAPI backend is running locally at http://localhost:8000. Read console logs for details.");
        } finally {
            // UI State: Restored
            btnPredict.disabled = false;
            btnText.textContent = "Verify Job Posting";
            btnSpinner.style.display = "none";
        }
    });

    function renderResults(data, payload) {
        // Toggle view
        resultEmpty.classList.add("hidden");
        resultContent.classList.remove("hidden");

        const isFake = data.fraudulent === 1;

        // Render Badge
        predictionText.textContent = data.prediction.toUpperCase();
        predictionBadge.className = "badge";
        predictionBadge.classList.add(isFake ? "badge-fake" : "badge-real");

        // Render Confidence Metric
        confidenceVal.textContent = `${data.confidence_percentage}%`;
        confidenceBar.className = "progress-fill";
        confidenceBar.classList.add(isFake ? "progress-fake" : "progress-real");
        
        // Wait minor delay to trigger smooth transition animation
        setTimeout(() => {
            confidenceBar.style.width = `${data.confidence_percentage}%`;
        }, 50);

        // Handle Demo Mode Alert
        if (data.demo_mode) {
            demoAlert.classList.remove("hidden");
            demoReasons.innerHTML = "";
            
            if (data.demo_reasons && data.demo_reasons.length > 0) {
                data.demo_reasons.forEach(reason => {
                    const li = document.createElement("li");
                    li.textContent = reason;
                    demoReasons.appendChild(li);
                });
            } else {
                const li = document.createElement("li");
                li.textContent = "Standard rule logic applied.";
                demoReasons.appendChild(li);
            }
        } else {
            demoAlert.classList.add("hidden");
        }

        // Generate Custom Insight items based on metadata
        if (payload.has_company_logo === 1) {
            insightLogo.innerHTML = `
                <i class="fa-solid fa-circle-check text-success"></i>
                <span>Company logo is present, reducing likelihood of standard job scams.</span>
            `;
        } else {
            insightLogo.innerHTML = `
                <i class="fa-solid fa-circle-exclamation text-danger"></i>
                <span>No company logo present. Over 80% of fake job postings omit logos.</span>
            `;
        }

        if (isFake) {
            insightText.innerHTML = `
                <i class="fa-solid fa-triangle-exclamation text-danger"></i>
                <span>Linguistic checks indicate warning signs associated with recruitment scam patterns.</span>
            `;
        } else {
            insightText.innerHTML = `
                <i class="fa-solid fa-circle-check text-success"></i>
                <span>Linguistic formatting matches authentic industry job posting descriptions.</span>
            `;
        }
    }
});
