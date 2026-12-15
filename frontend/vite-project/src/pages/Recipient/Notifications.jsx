import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

function Notifications() {
  const navigate = useNavigate();

  const [notifications, setNotifications] = useState(() => {
    const savedNotifications = localStorage.getItem(
      "recipientNotifications"
    );

    return savedNotifications
      ? JSON.parse(savedNotifications)
      : [
          {
            id: 1,
            title: "Blood Request Submitted",
            message:
              "Your blood request has been submitted successfully.",
            date: "29 September 2026",
            read: false,
          },
          {
            id: 2,
            title: "Request Update",
            message:
              "Your blood request is currently being processed.",
            date: "30 September 2026",
            read: false,
          },
        ];
  });

  // Mark all notifications as read when this page is opened
  useEffect(() => {
    const updatedNotifications = notifications.map(
      (notification) => ({
        ...notification,
        read: true,
      })
    );

    setNotifications(updatedNotifications);

    localStorage.setItem(
      "recipientNotifications",
      JSON.stringify(updatedNotifications)
    );
  }, []);

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed"
      style={{
        backgroundImage: "url('/dashboard-card-bg.png')",
      }}
    >
      <div className="min-h-screen bg-black/30">

        {/* Header */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-8 py-4">
          <div className="flex items-center justify-between">

            <div className="flex items-center gap-3">

              <div className="w-24 h-12 flex items-center justify-center overflow-visible">
                <img
                  src="/logo.png"
                  alt="Blood Bank Logo"
                  className="w-64 h-56 object-contain scale-180"
                />
              </div>

              <div>
                <h1 className="text-2xl font-bold text-white">
                  Revia Blood Bank
                </h1>

                <p className="text-sm text-white/80">
                  Recipient Dashboard
                </p>
              </div>

            </div>

            <button
              onClick={() => navigate("/recipient")}
              className="px-5 py-2 rounded-lg bg-red-600 text-white font-semibold hover:bg-red-700 transition"
            >
              Back
            </button>

          </div>
        </header>

        {/* Main */}
        <main className="px-6 py-10">

          <div className="max-w-5xl mx-auto">

            <h2 className="text-4xl font-bold text-white drop-shadow-lg">
              Notifications
            </h2>

            <p className="text-white/90 mt-2 text-lg">
              Stay updated about your blood requests.
            </p>

            <div className="mt-8 space-y-4">

              {notifications.length === 0 ? (

                <div className="bg-white rounded-2xl p-10 text-center shadow-xl">
                  <p className="text-gray-600 text-lg">
                    No notifications available.
                  </p>
                </div>

              ) : (

                notifications.map((notification) => (

                  <div
                    key={notification.id}
                    className="bg-white rounded-2xl p-6 shadow-xl"
                  >

                    <div className="flex items-start gap-4">

                      <div className="w-12 h-12 rounded-full bg-red-100 flex items-center justify-center flex-shrink-0">
                        <img
                          src="/notification.png"
                          alt="Notification"
                          className="w-7 h-7 object-contain"
                        />
                      </div>

                      <div className="flex-1">

                        <h3 className="text-lg font-bold text-gray-800">
                          {notification.title}
                        </h3>

                        <p className="text-gray-600 mt-2">
                          {notification.message}
                        </p>

                        <p className="text-sm text-gray-400 mt-3">
                          {notification.date}
                        </p>

                      </div>

                    </div>

                  </div>

                ))

              )}

            </div>

          </div>

        </main>

      </div>
    </div>
  );
}

export default Notifications;