import "./App.css";
import ParlantChatbox from "parlant-chat-react";

function App() {
  return (
    <div className="App">
      <div
        style={{
          width: "100%",
          height: "100vh",
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        <ParlantChatbox
          // server="/api"
          server="http://localhost:8800"
          agentId="eYS76R7fFF"
          // classNames={{
          //   agentMessage:
          //     "messageWrapper-0-1-31 nextSourceSameMessageWrapper-0-1-36 continuationMessageWrapper-0-1-33 my-agent-bubble",
          // }}
          // components={{
          //   agentMessage: ({ message, className }) => (
          //     <div
          //       className={className}
          //       dangerouslySetInnerHTML={{
          //         __html: message.data.message,
          //       }}
          //     />
          //   ),
          // }}
        />
      </div>
    </div>
  );
}

export default App;
