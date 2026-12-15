import { Routes, Route, Navigate } from "react-router-dom";

import Login from "./pages/Login";
import Register from "./pages/Register";
import Logout from "./pages/Logout";

import Donor from "./pages/Donor/Donor";
import MyProfile from "./pages/Donor/MyProfile";
import DonateBlood from "./pages/Donor/DonateBlood";
import DonationHistory from "./pages/Donor/DonationHistory";
import Appointments from "./pages/Donor/Appointments";
import Notifications from "./pages/Donor/Notifications";

import Recipient from "./pages/Recipient/Recipient";
import RequestBlood from "./pages/Recipient/RequestBlood";
import RecipientProfile from "./pages/Recipient/MyProfile";
import RequestHistory from "./pages/Recipient/RequestHistory";
import RecipientNotifications from "./pages/Recipient/Notifications";

import Admin from "./pages/Admin/Admin";
import TotalDonor from "./pages/Admin/TotalDonor";
import TotalRecipient from "./pages/Admin/TotalRecipient";
import BloodRequests from "./pages/Admin/BloodRequests";
import BloodStock from "./pages/Admin/BloodStock";
import Donation from "./pages/Admin/Donation";


function App() {
  return (
    <Routes>

      <Route
        path="/"
        element={<Navigate to="/login" replace />}
      />

      <Route
        path="/login"
        element={<Login />}
      />

      <Route
        path="/register"
        element={<Register />}
      />

      <Route path="/logout" element={<Logout />} />

      <Route
        path="/admin"
        element={<Admin />}
      />

      <Route path="/admin/donors" element={<TotalDonor />} />

      <Route path="/admin/recipients" element={<TotalRecipient />} />

      <Route path="/admin/blood-stock" element={<BloodStock />} />

      <Route path="/admin/blood-requests" element={<BloodRequests />} />

      <Route path="/admin/donations" element={<Donation />} />
      <Route
        path="/donor"
        element={<Donor />}
      />

      <Route
        path="/donor/profile"
        element={<MyProfile />}
      />

      <Route
        path="/donor/donate-blood"
        element={<DonateBlood />}
      />

      <Route
        path="/donor/donation-history"
        element={<DonationHistory />}
      />

      <Route
        path="/donor/appointments"
        element={<Appointments />}
      />

      <Route
        path="/donor/notifications"
        element={<Notifications />}
      />

      <Route
        path="/recipient"
        element={<Recipient />}
      />
      

      <Route
        path="/recipient/request-blood"
        element={<RequestBlood />}
      />

      <Route
        path="/recipient/profile"
        element={<RecipientProfile />}
      />

      <Route
        path="/recipient/request-history"
        element={<RequestHistory />}
      />

      <Route
        path="/recipient/notifications"
        element={<RecipientNotifications />}
      />

    </Routes>
  );
}

export default App;