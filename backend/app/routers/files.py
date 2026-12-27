from fastapi import APIRouter, Depends, File, UploadFile

from app.schemas import FileContent, FileSave, PasteRequest, TreeNode, WorkspaceCreated
from app.services import audit, workspace
from app.services.actor import Actor, get_actor
from app.services.language import detect_language

router = APIRouter()


def _created(root, saved: int, skipped: list[str]) -> WorkspaceCreated:
    return WorkspaceCreated(
        workspace_id=root.name,
        files_saved=saved,
        skipped=skipped,
        tree=workspace.build_tree(root),
    )


@router.post("/workspaces/paste", response_model=WorkspaceCreated)
def paste_code(body: PasteRequest, actor: Actor = Depends(get_actor)) -> WorkspaceCreated:
    rel = workspace.safe_relative_path(body.filename)
    _, root = workspace.create_workspace()
    saved, skipped = workspace.store_files(root, [(rel, body.content.encode("utf-8"))])

    audit.record(
        actor,
        "paste",
        f"Pasted {rel.as_posix()} ({len(body.content)} characters)",
        workspace_id=root.name,
        path=rel.as_posix(),
        after=body.content,
    )
    return _created(root, saved, skipped)


@router.post("/workspaces/upload", response_model=WorkspaceCreated)
async def upload_files(
    files: list[UploadFile] = File(...),
    actor: Actor = Depends(get_actor),
) -> WorkspaceCreated:
    items = []
    for upload in files:
        rel = workspace.safe_relative_path(upload.filename or "unnamed.txt")
        items.append((rel, await upload.read()))

    _, root = workspace.create_workspace()
    saved, skipped = workspace.store_files(root, items)

    audit.record(
        actor,
        "upload",
        f"Uploaded {saved} file(s), {len(skipped)} skipped",
        workspace_id=root.name,
        detail={"received": [rel.as_posix() for rel, _ in items], "skipped": skipped},
    )
    return _created(root, saved, skipped)


@router.post("/workspaces/zip", response_model=WorkspaceCreated)
async def upload_zip(file: UploadFile = File(...), actor: Actor = Depends(get_actor)) -> WorkspaceCreated:
    items = workspace.zip_to_items(await file.read())
    _, root = workspace.create_workspace()
    saved, skipped = workspace.store_files(root, items)

    audit.record(
        actor,
        "upload_zip",
        f"Uploaded ZIP: {saved} file(s) extracted, {len(skipped)} skipped",
        workspace_id=root.name,
        detail={"received": [rel.as_posix() for rel, _ in items], "skipped": skipped},
    )
    return _created(root, saved, skipped)


@router.get("/workspaces/{workspace_id}/tree", response_model=list[TreeNode])
def get_tree(workspace_id: str) -> list[dict]:
    root = workspace.get_root(workspace_id)
    return workspace.build_tree(root)


@router.get("/workspaces/{workspace_id}/file", response_model=FileContent)
def read_file(workspace_id: str, path: str) -> FileContent:
    root = workspace.get_root(workspace_id)
    rel = workspace.safe_relative_path(path)
    content = workspace.read_text(root, rel)
    return FileContent(path=rel.as_posix(), language=detect_language(rel.name), content=content)


@router.put("/workspaces/{workspace_id}/file", response_model=FileContent)
def save_file(workspace_id: str, body: FileSave, actor: Actor = Depends(get_actor)) -> FileContent:
    root = workspace.get_root(workspace_id)
    rel = workspace.safe_relative_path(body.path)

    before = workspace.read_text(root, rel)
    workspace.write_text(root, rel, body.content)

    # Only real changes are logged. Saving identical text is not a change.
    if before != body.content:
        net = len(body.content.splitlines()) - len(before.splitlines())
        audit.record(
            actor,
            "save",
            f"Changed {rel.as_posix()} (net {net:+d} line(s))",
            workspace_id=workspace_id,
            path=rel.as_posix(),
            before=before,
            after=body.content,
        )

    return FileContent(path=rel.as_posix(), language=detect_language(rel.name), content=body.content)