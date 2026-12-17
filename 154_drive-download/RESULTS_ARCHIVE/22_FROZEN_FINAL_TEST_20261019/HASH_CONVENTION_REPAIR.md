Before any model test prediction, prep failed because raw-byte hashes were compared to canonical dtype+shape+bytes hashes. The original canonical loader already verified the correct arrays. Corrected only this representation, preserved old source/logs, unchanged48-checkpoint manifest and authorization. Resumed same pass; completed predictions before fix=0.
Old runner SHA256: 59f57a169f6f052c332a58bb59f903d8cae62e3df3457a7b6bb38f32383a4690
New runner SHA256: 1eb2dc4623598a29deeee41ed4e23813894b2bff9a7942b70c678c5114753c41
