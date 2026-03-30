import { NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";
import { createClient } from "@/lib/supabase/server";

export async function POST(): Promise<NextResponse> {
  const supabase = await createClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ success: false, error: "Not authenticated" }, { status: 401 });
  }

  return new Promise((resolve) => {
    const projectRoot = "/Users/aaliev/Dev/Personal/BirdX";
    const scriptPath = path.join(projectRoot, "main.py");

    const pythonProcess = spawn("python3", [scriptPath, "--user-id", user.id], {
      cwd: projectRoot,
      env: {
        ...process.env,
      },
    });

    let output = "";
    let errorOutput = "";

    pythonProcess.stdout.on("data", (data) => {
      output += data.toString();
    });

    pythonProcess.stderr.on("data", (data) => {
      errorOutput += data.toString();
    });

    pythonProcess.on("close", (code) => {
      if (code === 0) {
        resolve(
          NextResponse.json({
            success: true,
            output: output,
          })
        );
      } else {
        resolve(
          NextResponse.json({
            success: false,
            error: errorOutput || `Process exited with code ${code}`,
            output: output,
          })
        );
      }
    });

    pythonProcess.on("error", (err) => {
      resolve(
        NextResponse.json({
          success: false,
          error: err.message,
        })
      );
    });
  }) as Promise<NextResponse>;
}
