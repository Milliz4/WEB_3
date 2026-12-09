import { defineStore } from "pinia";
import { ref, onBeforeMount } from "vue";
import { useRouter } from "vue-router";
import axios from "axios";
import Cookies from "js-cookie";

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const userName = ref(null);
    const role = ref(null);
    const router = useRouter();

    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        isAuthenticated.value = r.data.is_authenticated;
        userName.value = r.data.is_authenticated ? r.data.username : null;
        role.value = r.data.is_authenticated ? r.data.role : null;
    }

    async function login(username, password) {
        await axios.post('/api/profile/login/', { username, password });
        await fetchMe();
        router.push("/");
    }

    async function logout() {
        await axios.post("/api/profile/logout/");
        await fetchMe();
        router.push("/login");
    }

    onBeforeMount(() => {
        fetchMe();
    });

    return {
        isAuthenticated,
        userName,
        fetchMe,
        role,
        login,
        logout
    }
});

export { useProfileStore };
export default useProfileStore;