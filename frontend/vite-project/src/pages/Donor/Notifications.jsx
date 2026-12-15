import { useEffect, useState } from "react";


function Notifications() {
  const [notifications, setNotifications] = useState(() => {
    const savedNotifications = localStorage.getItem(
      "donorNotifications"
    );

    return savedNotifications
      ? JSON.parse(savedNotifications)
      : [];
  });

  useEffect(() => {
    // Mark all notifications as read
    const readNotifications = notifications.map(
      (notification) => ({
        ...notification,
        read: true,
      })
    );

    // Update React state
    setNotifications(readNotifications);

    // Update localStorage
    localStorage.setItem(
      "donorNotifications",
      JSON.stringify(readNotifications)
    );
  }, []);

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-fixed overflow-x-hidden"
      style={{
        backgroundImage: "url('/dashboard-card-bg.png')",
      }}
    >
      <div className="min-h-screen bg-black/30">

        {/* Header */}
        <header className="bg-white/20 backdrop-blur-md border-b border-white/30 px-3 py-3">
          <div className="flex items-center gap-10">

            <img
              src="/logo.png"
              alt="Blood Bank Logo"
              className="w-24 h-12 object-contain scale-150"
            />

            <div>
              <h1 className="text-2xl font-bold text-white">
                Reiva Blood Bank
              </h1>

              <p className="text-sm text-white/70">
                Donor Dashboard
              </p>
            </div>

          </div>
        </header>

        {/* Main */}
        <main className="flex flex-col items-center px-6 py-10">

          <h1 className="text-4xl font-bold text-[#c82853] mb-8">
            Notifications
          </h1>

          <div className="w-full max-w-3xl space-y-5">

            {notifications.length === 0 ? (
              <div className="bg-white/80 backdrop-blur-md rounded-2xl p-8 shadow-xl text-center">
                <p className="text-xl text-gray-600">
                  No notifications available.
                </p>
              </div>
            ) : (
              notifications.map((notification) => (
                <div
                  key={notification.id}
                  className="bg-white/80 backdrop-blur-md
                             rounded-2xl p-6 shadow-xl
                             border-l-4 border-red-600"
                >

                  <div className="flex items-start gap-4">

                    <img
                      src="/notification.png"
                      alt="Notification"
                      className="w-10 h-10 object-contain"
                    />

                    <div className="flex-1">

                      <h2 className="text-xl font-bold text-gray-800">
                        {notification.title}
                      </h2>

                      <p className="text-gray-600 mt-2">
                        {notification.message}
                      </p>

                      <p className="text-sm text-gray-500 mt-3">
                        {notification.date}
                      </p>

                    </div>

                  </div>

                </div>
              ))
            )}

          </div>

        </main>

      </div>
    </div>
  );
}

export default Notifications;