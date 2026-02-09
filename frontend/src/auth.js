/**
 * Auth Service
 * Provides a mock user for local development when Firebase is not configured.
 */

// Check if Firebase is properly configured
const FIREBASE_CONFIGURED = false; // Set to true and configure firebase.js when ready

export async function initAuth() {
    if (!FIREBASE_CONFIGURED) {
        // Return a mock user for local development
        console.log("Using mock authentication (Firebase not configured)");
        return {
            uid: "local-user-" + Math.random().toString(36).substring(7),
            isAnonymous: true
        };
    }

    // Original Firebase auth code (only runs if Firebase is configured)
    const { auth, db } = await import('./firebase');
    const { signInAnonymously, onAuthStateChanged } = await import("firebase/auth");
    const { doc, setDoc, getDoc } = await import("firebase/firestore");

    return new Promise((resolve, reject) => {
        onAuthStateChanged(auth, async (user) => {
            if (user) {
                console.log("User signed in anonymously:", user.uid);
                await ensureUserProfile(user, db, doc, setDoc, getDoc);
                resolve(user);
            } else {
                console.log("No user signed in. Attempting anonymous login...");
                try {
                    const userCredential = await signInAnonymously(auth);
                    const user = userCredential.user;
                    console.log("Signed in anonymously:", user.uid);
                    await ensureUserProfile(user, db, doc, setDoc, getDoc);
                    resolve(user);
                } catch (error) {
                    console.error("Error signing in anonymously:", error);
                    reject(error);
                }
            }
        });
    });
}

async function ensureUserProfile(user, db, doc, setDoc, getDoc) {
    const userRef = doc(db, "users", user.uid);
    const userSnap = await getDoc(userRef);

    if (!userSnap.exists()) {
        console.log("Creating new user profile...");
        try {
            await setDoc(userRef, {
                uid: user.uid,
                createdAt: new Date(),
                isAnonymous: true,
                farmLocation: null,
                crops: []
            });
            console.log("User profile created!");
        } catch (e) {
            console.error("Error creating user profile: ", e);
        }
    } else {
        console.log("User profile exists.");
    }
}
